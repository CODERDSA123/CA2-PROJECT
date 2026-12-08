"""
fix_ips.py — AnsibleOps IP Auto-Fixer
======================================
Jab bhi AWS instance stop/start karo aur IP badle,
sirf ye ek script chalao:

    python fix_ips.py

Ye script:
  1. Tumse nayi IPs poochega (ya AWS CLI se auto-detect karega)
  2. Database mein update karega
  3. .env file update karega
  4. Flask restart karega
"""

import sqlite3, os, sys, subprocess, re
from datetime import datetime

PROJECT = r"c:\Users\HP\Documents\DEVOPS PROJECT\ansible-web-server"
DB_PATH = os.path.join(PROJECT, "data", "ansibleops.db")
ENV_PATH = os.path.join(PROJECT, ".env")

def validate_ip(ip):
    pattern = r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$"
    return bool(re.match(pattern, ip.strip()))

def try_aws_cli():
    """Try to get IPs from AWS CLI automatically"""
    try:
        result = subprocess.run(
            ["aws", "ec2", "describe-instances",
             "--filters", "Name=instance-state-name,Values=running",
             "--query", "Reservations[*].Instances[*].[Tags[?Key=='Name'].Value|[0],PublicIpAddress,PrivateIpAddress]",
             "--output", "text"],
            capture_output=True, text=True, timeout=15
        )
        if result.returncode == 0 and result.stdout.strip():
            print("\n[AWS CLI] Running instances detected:")
            print(result.stdout.strip())
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return False

def update_db(control_ip, managed_ip, website_url):
    if not os.path.exists(DB_PATH):
        print(f"ERROR: DB not found: {DB_PATH}")
        return False
    now = datetime.utcnow().isoformat()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for key, val in [
        ("control_node_host", control_ip),
        ("managed_node_host", managed_ip),
        ("website_url",       website_url),
    ]:
        c.execute("INSERT OR REPLACE INTO settings (key, value, updated_at) VALUES (?,?,?)",
                  (key, val, now))
    conn.commit()
    conn.close()
    return True

def update_env(control_ip, managed_ip):
    if not os.path.exists(ENV_PATH):
        return
    with open(ENV_PATH, "r") as f:
        content = f.read()
    content = re.sub(r"CONTROL_NODE_HOST=.*", f"CONTROL_NODE_HOST={control_ip}", content)
    content = re.sub(r"MANAGED_NODE_HOST=.*", f"MANAGED_NODE_HOST={managed_ip}", content)
    content = re.sub(r"WEBSITE_URL=.*",       f"WEBSITE_URL=http://{managed_ip}", content)
    with open(ENV_PATH, "w") as f:
        f.write(content)

def kill_flask():
    try:
        subprocess.run(
            ["powershell", "-Command",
             "Get-Process python -ErrorAction SilentlyContinue | Where-Object {$_.MainWindowTitle -eq ''} | Stop-Process -Force"],
            capture_output=True, timeout=5
        )
    except:
        pass

# ── MAIN ──────────────────────────────────────────────────────────────────
print("=" * 55)
print("  AnsibleOps — IP Auto-Fixer")
print("=" * 55)
print("\nAWS instance start hone ke baad IPs badal gayi hain.")
print("Nayi IPs AWS Console se dekh ke yahan type karo:\n")

# Try AWS CLI first
aws_available = try_aws_cli()

# Get IPs from user
while True:
    control = input("\nControl Node ki NAYI Public IP (Enter): ").strip()
    if validate_ip(control):
        break
    print("  Invalid IP! Format: xxx.xxx.xxx.xxx")

while True:
    managed = input("Managed Node ki NAYI Public IP (Enter): ").strip()
    if validate_ip(managed):
        break
    print("  Invalid IP! Format: xxx.xxx.xxx.xxx")

website = f"http://{managed}"

print(f"\nUpdating:")
print(f"  Control Node : {control}")
print(f"  Managed Node : {managed}")
print(f"  Website URL  : {website}")

# Update DB
if update_db(control, managed, website):
    print("  [DB]  Updated ✓")
else:
    print("  [DB]  FAILED ✗")
    sys.exit(1)

# Update .env
update_env(control, managed)
print("  [.env] Updated ✓")

# Kill old Flask
kill_flask()
import time; time.sleep(1)

# Start Flask
flask_script = os.path.join(PROJECT, "app.py")
subprocess.Popen(
    ["python", flask_script],
    cwd=PROJECT,
    creationflags=subprocess.CREATE_NEW_CONSOLE
)
time.sleep(2)

print("\n" + "=" * 55)
print("  ✅ DONE! Sab update ho gaya!")
print("=" * 55)
print(f"\n  Dashboard: http://127.0.0.1:5000")
print(f"  Control  : {control}")
print(f"  Managed  : {managed}")
print(f"  Website  : {website}")
print("\n  Browser mein Ctrl+Shift+R dabao (hard refresh)")
print("  Phir 'Refresh All Status' button dabao")
print("\n  Flask new window mein start ho gaya hai.")
print("=" * 55)
