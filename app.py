"""Flask application entrypoint and REST API for AnsibleOps AWS DevOps Dashboard."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict

from flask import Flask, Response, jsonify, render_template, request

from config import CONFIG, resolve_ssh_connection
from services.analyzers import analyze_file, analyze_text
from services.ssh_ansible import (
    ALLOWED_PLAYBOOKS,
    APPROVED_OPERATIONS,
    check_control_node,
    check_firewall_status,
    check_managed_ping,
    check_nginx_status,
    collect_managed_telemetry,
    control_nginx_service,
    list_backups,
    read_control_inventory,
    read_control_playbook,
    run_approved_operation,
)
from services.storage import (
    clear_logs,
    get_effective_endpoints,
    get_logs,
    get_operation_counts,
    get_settings,
    get_snapshots,
    init_db,
    log_operation,
    record_snapshot,
    update_settings,
    utc_now_iso,
)
from services.website_health import check_website_health

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024  # 12 MB upload ceiling

init_db()


def _safe_ssh_summary() -> Dict[str, Any]:
    """Return non-sensitive SSH connection configuration metadata."""
    ssh_info = resolve_ssh_connection()
    return {
        "host": ssh_info.host,
        "port": ssh_info.port,
        "user": ssh_info.user,
        "key_configured": bool(ssh_info.key_path and ssh_info.key_exists),
        "key_source": ssh_info.key_source,
        "key_file_name": ssh_info.key_path.replace("\\", "/").rsplit("/", 1)[-1]
        if ssh_info.key_path
        else "",
    }


@app.route("/")
def index() -> str:
    """Serve the modular single-page DevOps dashboard shell."""
    return render_template(
        "index.html",
        control_ip=CONFIG.control_node_host,
        control_private_ip=CONFIG.control_node_private_ip,
        managed_ip=CONFIG.managed_node_host,
        managed_private_ip=CONFIG.managed_node_private_ip,
        managed_alias=CONFIG.managed_node_alias,
        website_url=CONFIG.website_url,
    )


@app.route("/api/status/overview", methods=["GET"])
def api_status_overview() -> Response:
    """Collect real connectivity, service, resource, and operation status from AWS."""
    is_manual = request.args.get("manual") == "1"

    with ThreadPoolExecutor(max_workers=5) as pool:
        fut_control = pool.submit(check_control_node)
        fut_ping = pool.submit(check_managed_ping)
        fut_nginx = pool.submit(check_nginx_status)
        fut_web = pool.submit(check_website_health)
        fut_telemetry = pool.submit(collect_managed_telemetry)

        control = fut_control.result()
        ping = fut_ping.result()
        nginx_cmd = fut_nginx.result()
        website = fut_web.result()
        telemetry = fut_telemetry.result()

    checked_at = utc_now_iso()
    telemetry_ok = bool(telemetry.get("online"))

    cpu = telemetry.get("cpu", {}) if telemetry_ok else {}
    mem = telemetry.get("memory", {}) if telemetry_ok else {}
    disk = telemetry.get("disk", {}) if telemetry_ok else {}
    firewall = telemetry.get("firewall", {}) if telemetry_ok else {}
    backups = telemetry.get("backups", {}) if telemetry_ok else {}

    if telemetry_ok or website.get("http_code") is not None:
        record_snapshot(
            cpu_pct=cpu.get("usage_pct"),
            load_1m=cpu.get("load_1m"),
            ram_pct=mem.get("used_pct"),
            ram_used_mb=mem.get("used_mb"),
            ram_total_mb=mem.get("total_mb"),
            disk_pct=disk.get("used_pct"),
            website_ms=website.get("response_time_ms"),
            website_code=website.get("http_code"),
        )

    if is_manual:
        overall_ok = control["online"] and ping["online"] and nginx_cmd["running"] and website["healthy"]
        log_operation(
            category="CONNECTIVITY",
            action="Manual Refresh All Status",
            target=f"{CONFIG.control_node_host} / {CONFIG.managed_node_host}",
            status="SUCCESS" if overall_ok else "FAILED",
            summary=(
                f"Control={control['status_label']}, Managed={ping['status_label']}, "
                f"Nginx={nginx_cmd['status_label']}, Web={website['status_label']}"
            ),
            duration_ms=max(control["duration_ms"], ping["duration_ms"], telemetry.get("duration_ms", 0)),
        )

    counts = get_operation_counts()
    settings = get_settings()
    snapshots = get_snapshots(limit=24)

    return jsonify(
        {
            "checked_at": checked_at,
            "aws_live_mode": control["online"] or ping["online"],
            "control_node": control,
            "managed_node": ping,
            "nginx": {
                "running": nginx_cmd["running"],
                "status_label": nginx_cmd["status_label"],
                "service_state": nginx_cmd["service_state"],
                "enabled_state": telemetry.get("nginx", {}).get("enabled_state", "")
                if telemetry_ok
                else "",
                "config_ok": telemetry.get("nginx", {}).get("config_ok", False)
                if telemetry_ok
                else False,
                "error": nginx_cmd["error"],
            },
            "website": website,
            "firewall": {
                "active": firewall.get("active", False) if telemetry_ok else False,
                "status_label": firewall.get("status_label", "UNKNOWN")
                if telemetry_ok
                else "UNREACHABLE",
                "ssh_protected": firewall.get("ssh_protected", False) if telemetry_ok else False,
                "http_allowed": firewall.get("http_allowed", False) if telemetry_ok else False,
            },
            "backups": {
                "latest_timestamp": backups.get("latest_timestamp", "Unavailable")
                if telemetry_ok
                else "Unavailable",
                "count": backups.get("count", 0) if telemetry_ok else 0,
            },
            "metrics": {
                "cpu_pct": cpu.get("usage_pct"),
                "load_1m": cpu.get("load_1m"),
                "cores": cpu.get("cores"),
                "ram_pct": mem.get("used_pct"),
                "ram_used_mb": mem.get("used_mb"),
                "ram_total_mb": mem.get("total_mb"),
                "disk_pct": disk.get("used_pct"),
                "disk_used_gb": disk.get("used_gb"),
                "disk_total_gb": disk.get("total_gb"),
                "uptime": telemetry.get("uptime", "") if telemetry_ok else "",
            },
            "operations": counts,
            "settings": settings,
            "snapshots": snapshots,
        }
    )


@app.route("/api/servers", methods=["GET"])
def api_servers() -> Response:
    """Return Control Node, Managed Node, SSH config status, and inventory details."""
    with ThreadPoolExecutor(max_workers=4) as pool:
        fut_control = pool.submit(check_control_node)
        fut_ping = pool.submit(check_managed_ping)
        fut_nginx = pool.submit(check_nginx_status)
        fut_inv = pool.submit(read_control_inventory)

        control = fut_control.result()
        managed = fut_ping.result()
        nginx = fut_nginx.result()
        inventory = fut_inv.result()

    return jsonify(
        {
            "checked_at": utc_now_iso(),
            "ssh": _safe_ssh_summary(),
            "control_node": control,
            "managed_node": managed,
            "nginx": nginx,
            "inventory": inventory,
        }
    )


@app.route("/api/monitoring", methods=["GET"])
def api_monitoring() -> Response:
    """Retrieve live telemetry from Managed Node via Ansible and return chart history."""
    with ThreadPoolExecutor(max_workers=2) as pool:
        fut_telemetry = pool.submit(collect_managed_telemetry)
        fut_web = pool.submit(check_website_health)
        telemetry = fut_telemetry.result()
        website = fut_web.result()

    if telemetry.get("online"):
        cpu = telemetry.get("cpu", {})
        mem = telemetry.get("memory", {})
        disk = telemetry.get("disk", {})
        record_snapshot(
            cpu_pct=cpu.get("usage_pct"),
            load_1m=cpu.get("load_1m"),
            ram_pct=mem.get("used_pct"),
            ram_used_mb=mem.get("used_mb"),
            ram_total_mb=mem.get("total_mb"),
            disk_pct=disk.get("used_pct"),
            website_ms=website.get("response_time_ms"),
            website_code=website.get("http_code"),
        )

    return jsonify(
        {
            "checked_at": utc_now_iso(),
            "telemetry": telemetry,
            "website": website,
            "snapshots": get_snapshots(limit=30),
        }
    )


@app.route("/api/automation/operations", methods=["GET"])
def api_automation_list() -> Response:
    """Return metadata for allowlisted Ansible automation operations and playbooks."""
    ops = [
        {
            "id": op["id"],
            "name": op["name"],
            "description": op["description"],
            "category": op["category"],
            "requires_confirm": op["requires_confirm"],
            "command_display": op["command_display"],
        }
        for op in APPROVED_OPERATIONS.values()
    ]
    return jsonify(
        {
            "operations": ops,
            "playbooks": sorted(ALLOWED_PLAYBOOKS),
        }
    )


@app.route("/api/automation/playbooks/<filename>", methods=["GET"])
def api_read_playbook(filename: str) -> tuple[Response, int] | Response:
    """Inspect an allowlisted playbook YAML file from the Control Node."""
    try:
        result = read_control_playbook(filename)
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/automation/run", methods=["POST"])
def api_automation_run() -> tuple[Response, int] | Response:
    """Execute one allowlisted Ansible operation on the Control Node."""
    payload = request.get_json(silent=True) or {}
    op_id = str(payload.get("operation_id", "")).strip()
    if not op_id or op_id not in APPROVED_OPERATIONS:
        return jsonify({"error": "Invalid or unapproved operation_id."}), 400

    result = run_approved_operation(op_id)
    return jsonify(result)


@app.route("/api/nginx/<action>", methods=["POST"])
def api_nginx_control(action: str) -> tuple[Response, int] | Response:
    """Control Nginx service state (start, stop, restart, reload) via Ansible."""
    try:
        result = control_nginx_service(action)
        status_after = check_nginx_status()
        result["nginx_status"] = status_after
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/backups", methods=["GET"])
def api_backups() -> Response:
    """List website backup archives on Managed Node."""
    data = list_backups()
    data["checked_at"] = utc_now_iso()
    return jsonify(data)


@app.route("/api/firewall", methods=["GET"])
def api_firewall() -> Response:
    """Fetch live UFW firewall status and rules from Managed Node."""
    data = check_firewall_status()
    data["checked_at"] = utc_now_iso()
    return jsonify(data)


@app.route("/api/website-health", methods=["GET"])
def api_website_health() -> Response:
    """Run live website HTTP check and retrieve Nginx config/log details."""
    with ThreadPoolExecutor(max_workers=2) as pool:
        fut_web = pool.submit(check_website_health)
        fut_tel = pool.submit(collect_managed_telemetry)
        web = fut_web.result()
        tel = fut_tel.result()

    nginx_info = tel.get("nginx", {}) if tel.get("online") else {}
    return jsonify(
        {
            "checked_at": utc_now_iso(),
            "website": web,
            "nginx": nginx_info,
            "managed_online": bool(tel.get("online")),
            "snapshots": get_snapshots(limit=30),
        }
    )


@app.route("/api/tools/analyze-text", methods=["POST"])
def api_analyze_text() -> tuple[Response, int] | Response:
    """Analyze pasted text and return word, character, frequency, and reading stats."""
    payload = request.get_json(silent=True) or {}
    text = payload.get("text", "")
    try:
        result = analyze_text(text)
        log_operation(
            category="TOOL",
            action="Text Analyzer",
            target="Workspace Tool",
            status="SUCCESS",
            summary=f"Analyzed {result['word_count']} words, {result['line_count']} lines",
        )
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/api/tools/analyze-file", methods=["POST"])
def api_analyze_file() -> tuple[Response, int] | Response:
    """Validate and analyze uploaded TXT, LOG, CSV, or JSON file."""
    uploaded = request.files.get("file")
    if uploaded is None:
        return jsonify({"error": "No file uploaded. Select a TXT, LOG, CSV, or JSON file."}), 400

    try:
        raw_bytes = uploaded.read()
        result = analyze_file(uploaded.filename or "", raw_bytes)
        log_operation(
            category="TOOL",
            action="File Analyzer",
            target=result["file_name"],
            status="SUCCESS",
            summary=f"Analyzed {result['file_type']} ({result['file_size_human']}, {result['total_lines']} lines)",
        )
        return jsonify(result)
    except ValueError as exc:
        log_operation(
            category="TOOL",
            action="File Analyzer",
            target=uploaded.filename or "unknown",
            status="FAILED",
            summary=str(exc),
            error=str(exc),
        )
        return jsonify({"error": str(exc)}), 400


@app.route("/api/logs", methods=["GET"])
def api_get_logs() -> Response:
    """Fetch filterable activity logs and operation statistics."""
    category = request.args.get("category", "ALL")
    status = request.args.get("status", "ALL")
    search = request.args.get("search", "").strip()
    limit = int(request.args.get("limit", "150"))
    logs = get_logs(category=category, status=status, search=search, limit=limit)
    return jsonify({"logs": logs, "counts": get_operation_counts()})


@app.route("/api/logs", methods=["DELETE"])
def api_clear_logs() -> Response:
    """Clear stored activity logs."""
    removed = clear_logs()
    return jsonify({"cleared": removed})


@app.route("/api/logs/export", methods=["GET"])
def api_export_logs() -> Response:
    """Download activity logs as JSON."""
    logs = get_logs(limit=500)
    return Response(
        response=jsonify({"exported_at": utc_now_iso(), "logs": logs}).get_data(as_text=True),
        status=200,
        mimetype="application/json",
        headers={"Content-Disposition": "attachment; filename=ansibleops-activity-logs.json"},
    )


@app.route("/api/settings", methods=["GET"])
def api_get_settings() -> Response:
    """Return runtime dashboard settings and infrastructure endpoints."""
    return jsonify(
        {
            "runtime": get_settings(),
            "ssh": _safe_ssh_summary(),
            "infrastructure": {
                "control_public_ip": CONFIG.control_node_host,
                "control_private_ip": CONFIG.control_node_private_ip,
                "control_user": CONFIG.control_node_user,
                "control_project_dir": CONFIG.control_node_project_dir,
                "managed_public_ip": CONFIG.managed_node_host,
                "managed_private_ip": CONFIG.managed_node_private_ip,
                "managed_alias": CONFIG.managed_node_alias,
                "ansible_group": CONFIG.ansible_group,
                "ansible_inventory": CONFIG.ansible_inventory,
                "website_url": CONFIG.website_url,
            },
        }
    )


@app.route("/api/settings/update-ips", methods=["POST"])
def api_update_ips() -> tuple[Response, int] | Response:
    """Hot-update Control Node and Managed Node Public IPs without restarting Flask."""
    payload = request.get_json(silent=True) or {}
    try:
        updated = update_settings(payload)
        ep = get_effective_endpoints()
        # Also update SSH config alias hostname in-memory reference is handled via
        # resolve_ssh_connection(host_override=...) — no restart needed.
        log_operation(
            category="SETTINGS",
            action="Update AWS Public IPs",
            target="Dashboard Runtime",
            status="SUCCESS",
            summary=(
                f"Control={ep['control_node_host']} | "
                f"Managed={ep['managed_node_host']} | "
                f"Website={ep['website_url']}"
            ),
        )
        return jsonify({
            "success": True,
            "runtime": updated,
            "effective": ep,
            "message": "IPs updated. Dashboard will use new addresses on next refresh — no restart required.",
        })
    except (ValueError, TypeError) as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/api/settings/effective-ips", methods=["GET"])
def api_effective_ips() -> Response:
    """Return the currently active IPs being used by the dashboard."""
    return jsonify(get_effective_endpoints())


@app.route("/api/settings", methods=["POST"])
def api_update_settings() -> tuple[Response, int] | Response:
    """Update non-secret runtime dashboard settings."""
    payload = request.get_json(silent=True) or {}
    try:
        updated = update_settings(payload)
        log_operation(
            category="SETTINGS",
            action="Update Settings",
            target="Dashboard Runtime",
            status="SUCCESS",
            summary=f"Auto-refresh={updated['auto_refresh_enabled']} ({updated['auto_refresh_seconds']}s)",
        )
        return jsonify({"runtime": updated})
    except (ValueError, TypeError) as exc:
        return jsonify({"error": f"Invalid setting value: {exc}"}), 400


@app.errorhandler(413)
def handle_large_upload(_err: Any) -> tuple[Response, int]:
    return jsonify({"error": "Uploaded file exceeds maximum allowed request size (12 MB)."}), 413


if __name__ == "__main__":
    app.run(
        host=CONFIG.flask_host,
        port=CONFIG.flask_port,
        debug=CONFIG.flask_debug,
        use_reloader=False,
    )
