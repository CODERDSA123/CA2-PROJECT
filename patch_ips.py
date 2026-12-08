"""One-shot patch: replace hardcoded CONFIG host references with dynamic endpoint lookups."""
import re

path = r"c:\Users\HP\Documents\DEVOPS PROJECT\ansible-web-server\services\ssh_ansible.py"
with open(path, "r", encoding="utf-8") as f:
    src = f.read()

original_len = len(src)

# 1. check_control_node offline return: public_ip
src = src.replace(
    '            "public_ip": CONFIG.control_node_host,\n            "private_ip": CONFIG.control_node_private_ip,\n            "project_dir": CONFIG.control_node_project_dir,\n            "duration_ms": res["duration_ms"],\n            "error": res["error"],',
    '            "public_ip": get_effective_endpoints()["control_node_host"],\n            "private_ip": CONFIG.control_node_private_ip,\n            "project_dir": CONFIG.control_node_project_dir,\n            "duration_ms": res["duration_ms"],\n            "error": res["error"],',
)

# 2. check_control_node online return: public_ip
src = src.replace(
    '        "public_ip": CONFIG.control_node_host,\n        "private_ip": CONFIG.control_node_private_ip,\n        "project_dir": CONFIG.control_node_project_dir,\n        "duration_ms": res["duration_ms"],\n        "error": "" if online else "Control node missing Ansible or ~/ansible-web-server",',
    '        "public_ip": get_effective_endpoints()["control_node_host"],\n        "private_ip": CONFIG.control_node_private_ip,\n        "project_dir": CONFIG.control_node_project_dir,\n        "duration_ms": res["duration_ms"],\n        "error": "" if online else "Control node missing Ansible or ~/ansible-web-server",',
)

# 3. check_managed_ping: public_ip and host_alias
src = src.replace(
    '        "host_alias": CONFIG.managed_node_alias,\n        "private_ip": CONFIG.managed_node_private_ip,\n        "public_ip": CONFIG.managed_node_host,',
    '        "host_alias": CONFIG.managed_node_alias,\n        "private_ip": CONFIG.managed_node_private_ip,\n        "public_ip": get_effective_endpoints()["managed_node_host"],',
)

with open(path, "w", encoding="utf-8") as f:
    f.write(src)

final_len = len(src)
print(f"Patched. Size: {original_len} -> {final_len}")
print("Dynamic refs:", src.count('get_effective_endpoints()'))
