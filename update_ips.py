import sqlite3, os, re
from datetime import datetime

PROJECT  = r"c:\Users\HP\Documents\DEVOPS PROJECT\ansible-web-server"
DB_PATH  = os.path.join(PROJECT, "data", "ansibleops.db")
ENV_PATH = os.path.join(PROJECT, ".env")

NEW_CONTROL = "100.51.53.138"
NEW_MANAGED = "184.195.245.49"
NEW_WEBSITE = "http://184.195.245.49"

now = datetime.utcnow().isoformat()

# Update DB
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
for key, val in [
    ("control_node_host", NEW_CONTROL),
    ("managed_node_host", NEW_MANAGED),
    ("website_url",       NEW_WEBSITE),
]:
    c.execute("INSERT OR REPLACE INTO settings (key, value, updated_at) VALUES (?,?,?)", (key, val, now))
    print(f"  DB: {key} = {val}")
conn.commit()
conn.close()

# Update .env
with open(ENV_PATH, "r") as f:
    content = f.read()
content = re.sub(r"CONTROL_NODE_HOST=.*", f"CONTROL_NODE_HOST={NEW_CONTROL}", content)
content = re.sub(r"MANAGED_NODE_HOST=.*", f"MANAGED_NODE_HOST={NEW_MANAGED}", content)
content = re.sub(r"WEBSITE_URL=.*",       f"WEBSITE_URL={NEW_WEBSITE}",       content)
with open(ENV_PATH, "w") as f:
    f.write(content)
print("  .env updated")

print("\n✅ DONE! Elastic IPs saved permanently!")
print(f"   Control Node : {NEW_CONTROL}")
print(f"   Managed Node : {NEW_MANAGED}")
print(f"   Website      : {NEW_WEBSITE}")
print("\n👉 Ab browser mein Ctrl+Shift+R dabao")
print("👉 'Refresh All Status' button dabao")
print("\n⚡ Ye IPs ab kabhi nahi badlengi!")
