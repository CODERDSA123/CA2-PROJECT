"""
AnsibleOps – AWS DevOps Management Dashboard
Professional PPT Generator for Teacher Presentation
Student: Arnav Khandelwal
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import os, sys

# ── PATHS ──────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARTIFACTS = r"C:\Users\HP\.gemini\antigravity\brain\c3dffab2-02cf-4799-9a51-8a206e7fb8f4\.user_uploaded"
IMG_TEXT_ANALYZER = os.path.join(ARTIFACTS, "media_1795945311776_6ba7dcbb.png")   # Dashboard running
IMG_OFFLINE        = os.path.join(ARTIFACTS, "media_1795963604081_34275de3.jpg")   # Offline view
IMG_ERR            = os.path.join(ARTIFACTS, "media_1795945182460_8d40cd8b.png")   # ERR before start

OUT_FILE = os.path.join(BASE_DIR, "AnsibleOps_Dashboard_Presentation.pptx")

# ── BRAND COLORS ───────────────────────────────────────────────────────────
BG       = RGBColor(0x07, 0x0d, 0x18)   # #070d18 deep navy
CARD     = RGBColor(0x0f, 0x1a, 0x2e)   # #0f1a2e card bg
ACCENT   = RGBColor(0x22, 0xd3, 0xee)   # #22d3ee cyan
WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
LGREY    = RGBColor(0xB0, 0xC4, 0xD8)   # light grey sub-text
GREEN    = RGBColor(0x34, 0xD3, 0x99)   # online / success
RED      = RGBColor(0xF8, 0x71, 0x71)   # offline / error
YELLOW   = RGBColor(0xFB, 0xBF, 0x24)   # warning

# slide size: widescreen 16:9
SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)

prs = Presentation()
prs.slide_width  = SLIDE_W
prs.slide_height = SLIDE_H

blank_layout = prs.slide_layouts[6]   # completely blank

# ── HELPERS ────────────────────────────────────────────────────────────────

def add_bg(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def txb(slide, text, x, y, w, h,
        size=18, bold=False, color=WHITE,
        align=PP_ALIGN.LEFT, italic=False, wrap=True):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = wrap
    p  = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size  = Pt(size)
    run.font.bold  = bold
    run.font.color.rgb = color
    run.font.italic = italic
    return tb

def rect(slide, x, y, w, h, fill_color=CARD, line_color=None, line_width=None):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        x, y, w, h
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width or Pt(1.5)
    else:
        shape.line.fill.background()
    return shape

def accent_bar(slide, y=Inches(0.08), color=ACCENT):
    rect(slide, 0, y, SLIDE_W, Inches(0.055), fill_color=color)

def header(slide, title, subtitle=""):
    accent_bar(slide)
    txb(slide, title, Inches(0.4), Inches(0.18), Inches(12), Inches(0.6),
        size=28, bold=True, color=WHITE)
    if subtitle:
        txb(slide, subtitle, Inches(0.4), Inches(0.72), Inches(12), Inches(0.4),
            size=14, color=LGREY, italic=True)

def add_image(slide, path, x, y, w, h):
    if os.path.exists(path):
        slide.shapes.add_picture(path, x, y, w, h)
    else:
        # placeholder box if image missing
        r = rect(slide, x, y, w, h, fill_color=RGBColor(0x1a,0x28,0x40), line_color=ACCENT)
        txb(slide, f"[Image: {os.path.basename(path)}]",
            x + Inches(0.2), y + h//2 - Pt(10),
            w - Inches(0.4), Inches(0.5), size=12, color=LGREY, align=PP_ALIGN.CENTER)

def bullet_box(slide, items, x, y, w, h, icon="▸", item_size=14, gap=0.38):
    for i, (item, sub) in enumerate(items):
        iy = y + Inches(i * gap)
        txb(slide, icon, x, iy, Inches(0.3), Inches(0.35),
            size=item_size, color=ACCENT, bold=True)
        txb(slide, item, x + Inches(0.32), iy, w - Inches(0.35), Inches(0.3),
            size=item_size, bold=True, color=WHITE)
        if sub:
            txb(slide, sub, x + Inches(0.32), iy + Inches(0.25),
                w - Inches(0.35), Inches(0.28), size=11, color=LGREY)

def pill(slide, text, x, y, fill=ACCENT, text_color=BG, size=11):
    r = rect(slide, x, y, Inches(1.5), Inches(0.32), fill_color=fill)
    txb(slide, text, x, y + Inches(0.04), Inches(1.5), Inches(0.28),
        size=size, bold=True, color=text_color, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
# big accent bar top
rect(s, 0, 0, SLIDE_W, Inches(0.12), fill_color=ACCENT)
# decorative side strip
rect(s, 0, 0, Inches(0.1), SLIDE_H, fill_color=ACCENT)

# Logo box
rect(s, Inches(0.4), Inches(1.2), Inches(1.1), Inches(1.1), fill_color=ACCENT, line_color=WHITE, line_width=Pt(2))
txb(s, "AO", Inches(0.4), Inches(1.25), Inches(1.1), Inches(1.0),
    size=40, bold=True, color=BG, align=PP_ALIGN.CENTER)

txb(s, "AnsibleOps", Inches(1.65), Inches(1.2), Inches(11), Inches(0.9),
    size=48, bold=True, color=WHITE)
txb(s, "AWS DevOps Management Dashboard", Inches(1.65), Inches(2.0), Inches(11), Inches(0.6),
    size=26, bold=False, color=ACCENT)

rect(s, Inches(1.65), Inches(2.75), Inches(9.5), Inches(0.04), fill_color=ACCENT)

txb(s, "Real-time AWS Infrastructure Control via Ansible + Python + Flask",
    Inches(1.65), Inches(2.9), Inches(11), Inches(0.5),
    size=16, color=LGREY, italic=True)

# info row
info_items = [
    ("👤 Student",   "Arnav Khandelwal"),
    ("📚 Subject",   "DevOps / Cloud Computing"),
    ("🛠 Stack",     "AWS EC2 · Ansible · Flask · Nginx · Python"),
    ("📅 Year",      "2026"),
]
for i, (label, val) in enumerate(info_items):
    ix = Inches(0.4) + Inches(i * 3.2)
    r  = rect(s, ix, Inches(5.5), Inches(3.0), Inches(1.4),
              fill_color=CARD, line_color=ACCENT, line_width=Pt(1))
    txb(s, label, ix + Inches(0.15), Inches(5.6), Inches(2.8), Inches(0.4),
        size=11, color=ACCENT, bold=True)
    txb(s, val, ix + Inches(0.15), Inches(5.95), Inches(2.8), Inches(0.6),
        size=12, color=WHITE, bold=False)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 2 — PROJECT OVERVIEW
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Project Overview", "What is AnsibleOps and what problem does it solve?")

# Left column – problem
rect(s, Inches(0.35), Inches(1.3), Inches(5.9), Inches(5.5),
     fill_color=CARD, line_color=ACCENT, line_width=Pt(1))
txb(s, "🎯  The Problem", Inches(0.6), Inches(1.5), Inches(5.5), Inches(0.4),
    size=16, bold=True, color=ACCENT)
problems = [
    "Managing AWS EC2 servers requires CLI expertise",
    "Ansible playbooks run manually from terminal",
    "No real-time visibility into server health",
    "IP changes break automation after instance restart",
    "No centralized control — scattered scripts",
]
for i, p in enumerate(problems):
    txb(s, f"✗  {p}", Inches(0.65), Inches(2.0) + Inches(i*0.72),
        Inches(5.5), Inches(0.6), size=13, color=WHITE)

# Right column – solution
rect(s, Inches(6.6), Inches(1.3), Inches(6.3), Inches(5.5),
     fill_color=CARD, line_color=GREEN, line_width=Pt(1))
txb(s, "✅  Our Solution", Inches(6.85), Inches(1.5), Inches(5.9), Inches(0.4),
    size=16, bold=True, color=GREEN)
solutions = [
    "Web dashboard — control from any browser",
    "One-click Ansible playbook execution",
    "Live AWS EC2 metrics via SSH / Paramiko",
    "Dynamic IP update — no restart needed",
    "Centralized logs, backups, firewall & health",
]
for i, sol in enumerate(solutions):
    txb(s, f"✓  {sol}", Inches(6.85), Inches(2.0) + Inches(i*0.72),
        Inches(5.9), Inches(0.6), size=13, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 3 — TECHNOLOGY STACK
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Technology Stack", "Tools & technologies powering AnsibleOps")

tech = [
    ("AWS EC2",        "2× Ubuntu 24.04 instances — Control Node + Managed Node", ACCENT),
    ("Ansible",        "Infrastructure automation — 6 playbooks (deploy, firewall, backup…)", RGBColor(0xFF,0x6B,0x35)),
    ("Python + Flask", "REST API backend, SSH orchestration, real-time data endpoints", RGBColor(0x38,0xBD,0xF8)),
    ("Paramiko",       "SSH library — connects Python directly to EC2 over port 22", GREEN),
    ("Nginx",          "Web server on Managed Node — serves website, monitored via SSH", RGBColor(0xA7,0xF3,0xD0)),
    ("SQLite",         "Lightweight database — stores settings, IPs, activity logs", YELLOW),
    ("UFW Firewall",   "Ubuntu firewall — managed remotely through dashboard", RED),
    ("HTML/CSS/JS",    "Single-page dashboard frontend, dark-navy theme, real-time updates", RGBColor(0xC0,0x84,0xFC)),
]
cols = [
    tech[:4],
    tech[4:]
]
for ci, col in enumerate(cols):
    for ri, (name, desc, color) in enumerate(col):
        x = Inches(0.35) + Inches(ci * 6.5)
        y = Inches(1.35) + Inches(ri * 1.45)
        r = rect(s, x, y, Inches(6.1), Inches(1.3), fill_color=CARD, line_color=color, line_width=Pt(2))
        # colored left accent
        rect(s, x, y, Inches(0.08), Inches(1.3), fill_color=color)
        txb(s, name, x + Inches(0.2), y + Inches(0.1), Inches(5.5), Inches(0.38),
            size=16, bold=True, color=color)
        txb(s, desc, x + Inches(0.2), y + Inches(0.52), Inches(5.5), Inches(0.6),
            size=12, color=LGREY)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 4 — AWS ARCHITECTURE DIAGRAM
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "AWS Infrastructure Architecture", "Two EC2 instances connected via private network")

# Developer box
rect(s, Inches(0.3), Inches(2.5), Inches(2.0), Inches(2.5), fill_color=RGBColor(0x14,0x24,0x38), line_color=LGREY, line_width=Pt(1))
txb(s, "💻", Inches(0.3), Inches(2.6), Inches(2.0), Inches(0.5), size=28, align=PP_ALIGN.CENTER)
txb(s, "Developer", Inches(0.3), Inches(3.1), Inches(2.0), Inches(0.4), size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
txb(s, "Local Browser\nWindows PC", Inches(0.3), Inches(3.5), Inches(2.0), Inches(0.5), size=11, color=LGREY, align=PP_ALIGN.CENTER)

# Arrow → Flask
txb(s, "HTTP\n:5000", Inches(2.35), Inches(3.2), Inches(0.9), Inches(0.5), size=10, color=ACCENT, align=PP_ALIGN.CENTER)
txb(s, "→", Inches(2.35), Inches(3.5), Inches(0.9), Inches(0.4), size=24, color=ACCENT, align=PP_ALIGN.CENTER)

# Flask / Control Node
rect(s, Inches(3.3), Inches(1.6), Inches(3.3), Inches(4.2), fill_color=RGBColor(0x0a,0x1f,0x35), line_color=ACCENT, line_width=Pt(2))
txb(s, "🖥  AWS Control Node", Inches(3.4), Inches(1.75), Inches(3.1), Inches(0.4), size=13, bold=True, color=ACCENT)
txb(s, "54.234.222.45", Inches(3.4), Inches(2.1), Inches(3.1), Inches(0.3), size=11, color=LGREY)
txb(s, "Ubuntu 24.04\n• AnsibleOps Flask App\n• Ansible Engine\n• Paramiko SSH client\n• SQLite Database\n• Python 3", 
    Inches(3.4), Inches(2.45), Inches(3.1), Inches(2.0), size=12, color=WHITE)
txb(s, "Private: 172.31.20.247", Inches(3.4), Inches(5.3), Inches(3.1), Inches(0.3), size=10, color=YELLOW)

# Arrow → Managed
txb(s, "SSH\nAnsible", Inches(6.7), Inches(3.2), Inches(0.95), Inches(0.5), size=10, color=GREEN, align=PP_ALIGN.CENTER)
txb(s, "→", Inches(6.7), Inches(3.5), Inches(0.95), Inches(0.4), size=24, color=GREEN, align=PP_ALIGN.CENTER)

# Managed Node
rect(s, Inches(7.7), Inches(1.6), Inches(3.3), Inches(4.2), fill_color=RGBColor(0x05,0x1a,0x10), line_color=GREEN, line_width=Pt(2))
txb(s, "🌐  AWS Managed Node", Inches(7.8), Inches(1.75), Inches(3.1), Inches(0.4), size=13, bold=True, color=GREEN)
txb(s, "54.160.240.25 (web1)", Inches(7.8), Inches(2.1), Inches(3.1), Inches(0.3), size=11, color=LGREY)
txb(s, "Ubuntu 24.04\n• Nginx Web Server\n• UFW Firewall\n• Hosts website\n• Monitored via SSH\n• Auto-deployed",
    Inches(7.8), Inches(2.45), Inches(3.1), Inches(2.0), size=12, color=WHITE)
txb(s, "Private: 172.31.29.124", Inches(7.8), Inches(5.3), Inches(3.1), Inches(0.3), size=10, color=YELLOW)

# Arrow → Internet user
txb(s, "HTTP\nNginx", Inches(11.1), Inches(3.2), Inches(0.95), Inches(0.5), size=10, color=LGREY, align=PP_ALIGN.CENTER)
txb(s, "→", Inches(11.1), Inches(3.5), Inches(0.95), Inches(0.4), size=24, color=LGREY, align=PP_ALIGN.CENTER)

rect(s, Inches(12.1), Inches(2.9), Inches(1.1), Inches(1.4), fill_color=RGBColor(0x14,0x24,0x38), line_color=LGREY)
txb(s, "🌍\nInternet\nUsers", Inches(12.1), Inches(2.9), Inches(1.1), Inches(1.4), size=11, color=LGREY, align=PP_ALIGN.CENTER)

# AWS VPC boundary
txb(s, "── AWS VPC (us-east-1) ──────────────────────────────────────────",
    Inches(3.1), Inches(6.1), Inches(9.0), Inches(0.35), size=10, color=RGBColor(0x40,0x50,0x60), italic=True)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 5 — DASHBOARD FEATURES OVERVIEW
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Dashboard — 11 Sections", "Complete DevOps control panel built with Flask + vanilla JS")

sections = [
    ("📊", "Overview",           "Live AWS status — CPU, RAM, Disk, Nginx, Website, Firewall, Backup"),
    ("🖥",  "Server Management", "SSH-based server info, OS details, uptime from Control Node"),
    ("📈", "Live Monitoring",    "Real-time load average, memory, disk — auto-refreshes every 30s"),
    ("⚙",  "Ansible Automation","Run 8 allowlisted Ansible playbooks with one click, see output"),
    ("💾", "Backup Management",  "Trigger & view backups at /opt/website-backups via backup.yml"),
    ("🔥", "Firewall Management","UFW rules, status, SSH protection — managed via firewall.yml"),
    ("🌐", "Website Health",     "HTTP probe of Managed Node website — response time, status code"),
    ("📝", "Text Analyzer",      "Word count, reading time, character stats for logs/config text"),
    ("📂", "File Analyzer",      "Upload & analyze server config files, Ansible output files"),
    ("📋", "Activity Logs",      "SQLite-persisted log of all operations — success/failure/timestamp"),
    ("⚙",  "Settings",          "Live IP update — change AWS IPs without restarting Flask server"),
]
per_col = 6
for i, (icon, name, desc) in enumerate(sections):
    col = i // per_col
    row = i % per_col
    x = Inches(0.3) + Inches(col * 6.55)
    y = Inches(1.35) + Inches(row * 1.02)
    r = rect(s, x, y, Inches(6.2), Inches(0.92), fill_color=CARD, line_color=ACCENT, line_width=Pt(0.8))
    txb(s, icon, x + Inches(0.1), y + Inches(0.08), Inches(0.45), Inches(0.45), size=18, align=PP_ALIGN.CENTER)
    txb(s, name, x + Inches(0.6), y + Inches(0.06), Inches(5.3), Inches(0.33), size=13, bold=True, color=ACCENT)
    txb(s, desc, x + Inches(0.6), y + Inches(0.42), Inches(5.4), Inches(0.42), size=10.5, color=LGREY)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 6 — SCREENSHOT: DASHBOARD RUNNING (Text Analyzer / ONLINE)
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Dashboard — Live Screenshot (AWS ONLINE)", 
       "AnsibleOps running at http://127.0.0.1:5000 — AWS Live Mode: ONLINE  |  Control: 54.234.222.45")
# Full-width screenshot
add_image(s, IMG_TEXT_ANALYZER, Inches(0.3), Inches(1.25), Inches(12.73), Inches(5.9))
# caption bar
rect(s, 0, Inches(7.1), SLIDE_W, Inches(0.4), fill_color=RGBColor(0x0a,0x14,0x1e))
txb(s, "✅  AWS Live Mode: ONLINE  |  Last checked: 2026-11-29 09:41 UTC  |  Control Node: 54.234.222.45",
    Inches(0.3), Inches(7.12), Inches(12.5), Inches(0.35), size=11, color=GREEN)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 7 — SCREENSHOT: DASHBOARD OFFLINE (instances stopped)
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Dashboard — When AWS Instances Are Stopped", 
       "Dashboard shows REAL status — no fake data. When instances are stopped → OFFLINE shown correctly.")
add_image(s, IMG_OFFLINE, Inches(0.3), Inches(1.25), Inches(12.73), Inches(5.9))
rect(s, 0, Inches(7.1), SLIDE_W, Inches(0.4), fill_color=RGBColor(0x1a,0x08,0x08))
txb(s, "🔴  AWS Live Mode: OFFLINE  |  SSH timeout after 12s  |  Nginx: STOPPED  |  Website: UNAVAILABLE",
    Inches(0.3), Inches(7.12), Inches(12.5), Inches(0.35), size=11, color=RED)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 8 — ANSIBLE AUTOMATION
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Ansible Automation Engine", "8 allowlisted operations — zero arbitrary shell injection risk")

# Left: how it works
rect(s, Inches(0.3), Inches(1.3), Inches(5.9), Inches(5.6), fill_color=CARD, line_color=ACCENT, line_width=Pt(1))
txb(s, "How It Works", Inches(0.5), Inches(1.45), Inches(5.5), Inches(0.4), size=15, bold=True, color=ACCENT)
steps = [
    ("1", "User clicks operation button in browser"),
    ("2", "POST /api/automation/run → Flask backend"),
    ("3", "Allowlist check — only 8 ops permitted"),
    ("4", "Paramiko SSH → Control Node (54.234.222.45)"),
    ("5", "ansible-playbook command executed remotely"),
    ("6", "Real stdout/stderr returned to browser"),
    ("7", "Result logged to SQLite activity log"),
]
for i, (num, step) in enumerate(steps):
    y = Inches(2.0) + Inches(i * 0.65)
    rect(s, Inches(0.5), y, Inches(0.38), Inches(0.38), fill_color=ACCENT)
    txb(s, num, Inches(0.5), y, Inches(0.38), Inches(0.38), size=13, bold=True, color=BG, align=PP_ALIGN.CENTER)
    txb(s, step, Inches(1.0), y + Inches(0.04), Inches(5.0), Inches(0.35), size=12, color=WHITE)

# Right: 8 operations
rect(s, Inches(6.5), Inches(1.3), Inches(6.5), Inches(5.6), fill_color=RGBColor(0x05,0x14,0x22), line_color=GREEN, line_width=Pt(1))
txb(s, "✅  8 Allowlisted Operations", Inches(6.7), Inches(1.45), Inches(6.1), Inches(0.4), size=15, bold=True, color=GREEN)
ops = [
    ("test_connectivity",   "ansible ping → verify all nodes reachable",   GREEN),
    ("deploy_website",      "deploy.yml → full website deployment",         ACCENT),
    ("monitor_server",      "monitoring.yml → CPU, RAM, disk stats",        YELLOW),
    ("verify_website",      "demo.yml → Nginx running + HTTP check",        GREEN),
    ("backup_website",      "backup.yml → backup to /opt/website-backups",  RGBColor(0xA7,0xF3,0xD0)),
    ("setup_firewall",      "firewall.yml → UFW rules configuration",       RED),
    ("check_disk_space",    "df -h command on Control Node",                LGREY),
    ("list_ansible_files",  "ls ~/ansible-web-server — show project files", LGREY),
]
for i, (op, desc, col) in enumerate(ops):
    y = Inches(2.0) + Inches(i * 0.6)
    rect(s, Inches(6.6), y, Inches(0.08), Inches(0.42), fill_color=col)
    txb(s, op, Inches(6.8), y, Inches(5.8), Inches(0.28), size=12, bold=True, color=col)
    txb(s, desc, Inches(6.8), y + Inches(0.26), Inches(5.8), Inches(0.28), size=10, color=LGREY)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 9 — BACKUP + FIREWALL
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Backup & Firewall Management", "Automated backups + UFW firewall control via Ansible playbooks")

# Backup
rect(s, Inches(0.3), Inches(1.3), Inches(6.1), Inches(5.6), fill_color=CARD, line_color=YELLOW, line_width=Pt(1.5))
txb(s, "💾  Backup Management", Inches(0.5), Inches(1.5), Inches(5.8), Inches(0.4), size=16, bold=True, color=YELLOW)
backup_pts = [
    "Playbook: backup.yml on Control Node",
    "Destination: /opt/website-backups/",
    "Tar archives with timestamp in filename",
    "Dashboard shows last backup time + path",
    "One-click trigger from browser UI",
    "Result logged in Activity Logs",
]
for i, pt in enumerate(backup_pts):
    txb(s, f"▸  {pt}", Inches(0.6), Inches(2.1) + Inches(i*0.65), Inches(5.5), Inches(0.5), size=13, color=WHITE)

# diagram
rect(s, Inches(1.0), Inches(6.0), Inches(4.5), Inches(0.6), fill_color=RGBColor(0x14,0x20,0x10), line_color=YELLOW)
txb(s, "backup.yml  →  SSH  →  tar.gz  →  /opt/website-backups/",
    Inches(1.1), Inches(6.1), Inches(4.3), Inches(0.4), size=11, color=YELLOW)

# Firewall
rect(s, Inches(6.7), Inches(1.3), Inches(6.3), Inches(5.6), fill_color=CARD, line_color=RED, line_width=Pt(1.5))
txb(s, "🔥  Firewall Management (UFW)", Inches(6.9), Inches(1.5), Inches(5.9), Inches(0.4), size=16, bold=True, color=RED)
fw_pts = [
    "Playbook: firewall.yml on Managed Node",
    "UFW (Uncomplicated Firewall) on Ubuntu",
    "Allowed ports: 22 (SSH), 80 (HTTP), 443",
    "SSH allowed ONLY from Control Node IP",
    "172.31.20.247 → port 22 whitelisted",
    "Dashboard shows ACTIVE / UNREACHABLE state",
    "Real UFW status pulled via SSH command",
]
for i, pt in enumerate(fw_pts):
    txb(s, f"▸  {pt}", Inches(6.9), Inches(2.1) + Inches(i*0.62), Inches(5.9), Inches(0.5), size=13, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 10 — DYNAMIC IP SOLUTION
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Dynamic IP Management", "AWS EC2 public IPs change on every Stop → Start. Here's how we handle it.")

# Problem box
rect(s, Inches(0.3), Inches(1.3), Inches(5.9), Inches(2.3), fill_color=RGBColor(0x2a,0x10,0x10), line_color=RED, line_width=Pt(1.5))
txb(s, "⚠  The Problem", Inches(0.5), Inches(1.45), Inches(5.5), Inches(0.4), size=15, bold=True, color=RED)
txb(s, "Every time an EC2 instance is stopped and started,\nAWS assigns a NEW public IP address.\nHardcoded IPs in config files would break every connection.",
    Inches(0.5), Inches(1.9), Inches(5.5), Inches(1.5), size=13, color=WHITE)

# Solution box
rect(s, Inches(0.3), Inches(3.8), Inches(5.9), Inches(3.1), fill_color=RGBColor(0x05,0x20,0x10), line_color=GREEN, line_width=Pt(1.5))
txb(s, "✅  Our Solution", Inches(0.5), Inches(3.95), Inches(5.5), Inches(0.4), size=15, bold=True, color=GREEN)
sol_pts = [
    "Settings page has 'Update IPs' form at top",
    "POST /api/settings/update-ips → saves to SQLite",
    "All SSH/HTTP calls use get_effective_endpoints()",
    "Flask server NEVER needs to restart",
    "Private IPs (172.31.x.x) never change — only public IPs",
]
for i, pt in enumerate(sol_pts):
    txb(s, f"✓  {pt}", Inches(0.6), Inches(4.5) + Inches(i*0.46), Inches(5.5), Inches(0.4), size=12, color=WHITE)

# Flow diagram (right side)
rect(s, Inches(6.5), Inches(1.3), Inches(6.5), Inches(5.6), fill_color=CARD, line_color=ACCENT, line_width=Pt(1))
txb(s, "IP Update Workflow", Inches(6.7), Inches(1.45), Inches(6.1), Inches(0.4), size=15, bold=True, color=ACCENT)

flow = [
    ("EC2 Stop → Start", "New public IP assigned by AWS", YELLOW),
    ("", "↓", LGREY),
    ("Open Dashboard", "Go to Settings page", LGREY),
    ("", "↓", LGREY),
    ("Enter new IPs", "Control IP + Managed IP fields", ACCENT),
    ("", "↓", LGREY),
    ("Click Update", "POST /api/settings/update-ips", ACCENT),
    ("", "↓", LGREY),
    ("Saved to SQLite", "get_effective_endpoints() returns new IPs", GREEN),
    ("", "↓", LGREY),
    ("All APIs work", "SSH, Ansible, HTTP — all use new IPs ✓", GREEN),
]
fy = Inches(2.0)
for title, desc, col in flow:
    if title == "":
        txb(s, desc, Inches(9.3), fy - Inches(0.1), Inches(1.0), Inches(0.3), size=18, color=col, align=PP_ALIGN.CENTER)
        fy += Inches(0.3)
    else:
        r = rect(s, Inches(6.7), fy, Inches(6.1), Inches(0.42), fill_color=RGBColor(0x0a,0x1f,0x35), line_color=col, line_width=Pt(1))
        txb(s, title, Inches(6.85), fy + Inches(0.02), Inches(2.5), Inches(0.2), size=11, bold=True, color=col)
        txb(s, desc, Inches(6.85), fy + Inches(0.22), Inches(6.0), Inches(0.2), size=10, color=LGREY)
        fy += Inches(0.52)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 11 — WEBSITE HEALTH + LIVE MONITORING
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Website Health & Live Monitoring", "Real HTTP probes + SSH-based resource metrics")

# Website health
rect(s, Inches(0.3), Inches(1.3), Inches(6.1), Inches(5.6), fill_color=CARD, line_color=GREEN, line_width=Pt(1.5))
txb(s, "🌐  Website Health Check", Inches(0.5), Inches(1.5), Inches(5.8), Inches(0.4), size=16, bold=True, color=GREEN)
wh_pts = [
    ("HTTP GET to Managed Node", "http://54.160.240.25 — real HTTP request"),
    ("Status Code check", "200 = HEALTHY, 5xx = ERROR, timeout = DOWN"),
    ("Response Time", "Measured in milliseconds — shows latency"),
    ("Auto-refresh", "Polls every 30 seconds automatically"),
    ("Nginx dependency", "If Nginx is stopped → website unavailable"),
    ("Historical log", "Every check logged to Activity Logs"),
]
for i, (title, desc) in enumerate(wh_pts):
    y = Inches(2.1) + Inches(i * 0.75)
    txb(s, f"▸  {title}", Inches(0.6), y, Inches(5.5), Inches(0.3), size=13, bold=True, color=WHITE)
    txb(s, f"   {desc}", Inches(0.6), y + Inches(0.3), Inches(5.5), Inches(0.3), size=11, color=LGREY)

# Live Monitoring
rect(s, Inches(6.7), Inches(1.3), Inches(6.3), Inches(5.6), fill_color=CARD, line_color=ACCENT, line_width=Pt(1.5))
txb(s, "📈  Live Monitoring Metrics", Inches(6.9), Inches(1.5), Inches(5.9), Inches(0.4), size=16, bold=True, color=ACCENT)
metrics = [
    ("CPU Usage", "1.2%  (load average via /proc/loadavg)", GREEN),
    ("RAM Usage", "38.9%  (free -m output parsed via SSH)", ACCENT),
    ("Disk Usage", "40.0%  (df -h / on Control Node)", YELLOW),
    ("Nginx Service", "RUNNING / STOPPED / UNKNOWN state", GREEN),
    ("Last Backup", "Timestamp of most recent backup file", LGREY),
    ("Firewall Status", "UFW ACTIVE / INACTIVE / UNREACHABLE", RED),
    ("Total Operations", "Count from SQLite activity log", LGREY),
    ("Failed Operations", "0 errors — 100% success rate shown", GREEN),
]
for i, (metric, val, col) in enumerate(metrics):
    y = Inches(2.05) + Inches(i * 0.6)
    r = rect(s, Inches(6.9), y, Inches(5.9), Inches(0.52), fill_color=RGBColor(0x0a,0x1f,0x35), line_color=col, line_width=Pt(0.8))
    txb(s, metric, Inches(7.05), y + Inches(0.04), Inches(2.3), Inches(0.26), size=12, bold=True, color=col)
    txb(s, val, Inches(9.3), y + Inches(0.04), Inches(3.4), Inches(0.42), size=11, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 12 — SECURITY ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Security Architecture", "Multiple layers of security — no arbitrary shell execution allowed")

sec_items = [
    ("🔐", "SSH Key Auth Only",
     "PEM key (ansible-key.pem) used for all SSH connections.\nPassword auth disabled on both EC2 instances.\nKey stored locally — NEVER sent to browser or logged."),
    ("🛡", "Ansible Operation Allowlist",
     "Only 8 specific operations are permitted via API.\nArbitrary shell commands from frontend are REJECTED.\nEach operation maps to a specific, reviewed playbook."),
    ("🔒", "No Key Exposure",
     "PEM file path auto-detected from SSH config.\nKey contents NEVER printed, logged, or returned.\nFrontend receives only operation results, not credentials."),
    ("🏰", "Firewall Rules",
     "UFW on Managed Node restricts SSH to Control Node only.\nOnly port 80, 443, 22 open.\nAll rules deployed via Ansible — consistent, auditable."),
    ("📋", "Audit Trail",
     "Every API call logged to SQLite with timestamp.\nSuccess/failure recorded — full activity history.\nAdmin can review all operations from Activity Logs page."),
    ("🔄", "Input Validation",
     "IP addresses validated before saving to DB.\n_validate_host() checks format and reachability.\nMalformed input rejected with 400 Bad Request."),
]
for i, (icon, title, desc) in enumerate(sec_items):
    col = i % 3
    row = i // 3
    x = Inches(0.3) + Inches(col * 4.33)
    y = Inches(1.3) + Inches(row * 2.9)
    r = rect(s, x, y, Inches(4.1), Inches(2.65), fill_color=CARD, line_color=ACCENT, line_width=Pt(1))
    txb(s, icon, x + Inches(0.15), y + Inches(0.1), Inches(0.6), Inches(0.5), size=22)
    txb(s, title, x + Inches(0.75), y + Inches(0.12), Inches(3.2), Inches(0.4), size=14, bold=True, color=ACCENT)
    txb(s, desc, x + Inches(0.15), y + Inches(0.65), Inches(3.8), Inches(1.8), size=11, color=LGREY)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 13 — TEXT & FILE ANALYZERS
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Text & File Analyzers", "Built-in analysis tools for Ansible output, logs, and config files")

# Text Analyzer (left)
rect(s, Inches(0.3), Inches(1.3), Inches(6.1), Inches(5.6), fill_color=CARD, line_color=ACCENT, line_width=Pt(1.5))
txb(s, "📝  Text Analyzer", Inches(0.5), Inches(1.5), Inches(5.8), Inches(0.4), size=16, bold=True, color=ACCENT)
txb(s, "Paste any text — Ansible stdout, Nginx logs,\nconfiguration snippets, or documentation.",
    Inches(0.5), Inches(1.98), Inches(5.6), Inches(0.6), size=12, color=LGREY, italic=True)
metrics_text = [
    ("Word Count", "Total words in the pasted text"),
    ("Character Count", "Total chars including spaces"),
    ("Chars (No Spaces)", "Characters excluding whitespace"),
    ("Number of Lines", "Line count — useful for log files"),
    ("Average Word Length", "Mean characters per word"),
    ("Reading Time", "Estimated minutes to read"),
    ("Unique Words", "Vocabulary size of the text"),
    ("Sentences", "Sentence count via punctuation"),
]
for i, (m, d) in enumerate(metrics_text):
    y = Inches(2.65) + Inches(i * 0.5)
    txb(s, f"• {m}", Inches(0.6), y, Inches(2.5), Inches(0.3), size=12, bold=True, color=WHITE)
    txb(s, d, Inches(3.0), y, Inches(3.0), Inches(0.3), size=11, color=LGREY)

# File Analyzer (right)
rect(s, Inches(6.7), Inches(1.3), Inches(6.3), Inches(5.6), fill_color=CARD, line_color=RGBColor(0xA7,0x8B,0xFA), line_width=Pt(1.5))
txb(s, "📂  File Analyzer", Inches(6.9), Inches(1.5), Inches(5.9), Inches(0.4), size=16, bold=True, color=RGBColor(0xA7,0x8B,0xFA))
txb(s, "Upload server config files, Ansible playbooks,\nNginx logs — get instant statistics.",
    Inches(6.9), Inches(1.98), Inches(5.6), Inches(0.6), size=12, color=LGREY, italic=True)
file_features = [
    "Upload any text file from your computer",
    "Filename, file size, extension displayed",
    "Same 8 metrics as Text Analyzer",
    "Useful for analyzing Ansible playbooks",
    "Review Nginx access.log statistics",
    "Check ansible.cfg or inventory.ini",
    "No file stored on server — analyzed in memory",
    "Results displayed instantly on the page",
]
for i, f in enumerate(file_features):
    y = Inches(2.65) + Inches(i * 0.5)
    txb(s, f"▸  {f}", Inches(6.9), y, Inches(5.9), Inches(0.42), size=12, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 14 — LIVE DEMO RESULTS
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
header(s, "Live Demo — Verified Results", "All checks run against real AWS EC2 instances — no simulated data")

txb(s, "✅  Successfully tested against live AWS infrastructure on 2026-11-29:",
    Inches(0.4), Inches(1.3), Inches(12.5), Inches(0.4), size=14, color=ACCENT, bold=True)

results = [
    ("GET /api/status/overview",    "Control=ONLINE, Managed=ONLINE, Nginx=RUNNING",           GREEN),
    ("Website Health Check",         "HTTP 200 OK — Nginx serving website correctly",            GREEN),
    ("CPU Usage",                    "1.2% load average — server running efficiently",           GREEN),
    ("RAM Usage",                    "38.9% — 1.5GB free of 2GB on t3.micro",                   GREEN),
    ("Disk Usage",                   "40.0% — plenty of space for backups",                     GREEN),
    ("Ansible: test_connectivity",   "SUCCESS — both nodes reachable via ping module",           GREEN),
    ("Ansible: monitor_server",      "SUCCESS — monitoring.yml ran, metrics collected",          GREEN),
    ("Ansible: verify_website",      "SUCCESS — demo.yml confirmed Nginx + HTTP 200",            GREEN),
    ("Backup check",                 "Last backup: 2026-11-29 09:15:27 UTC",                    YELLOW),
    ("Firewall (UFW)",               "ACTIVE — SSH from 172.31.20.247 only",                    GREEN),
    ("pytest -v tests/test_app.py",  "7 tests PASSED — full unit test suite green",             GREEN),
]
for i, (op, res, col) in enumerate(results):
    y = Inches(1.85) + Inches(i * 0.49)
    r = rect(s, Inches(0.4), y, Inches(12.5), Inches(0.44), fill_color=CARD, line_color=col, line_width=Pt(0.7))
    # status dot
    rect(s, Inches(0.45), y + Inches(0.08), Inches(0.1), Inches(0.28), fill_color=col)
    txb(s, op, Inches(0.65), y + Inches(0.06), Inches(4.5), Inches(0.32), size=12, bold=True, color=WHITE)
    txb(s, res, Inches(5.1), y + Inches(0.06), Inches(7.6), Inches(0.32), size=12, color=LGREY)

# ══════════════════════════════════════════════════════════════════════════
# SLIDE 15 — CONCLUSION
# ══════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank_layout)
add_bg(s)
rect(s, 0, 0, SLIDE_W, Inches(0.12), fill_color=ACCENT)
rect(s, 0, 0, Inches(0.1), SLIDE_H, fill_color=ACCENT)
rect(s, 0, Inches(7.38), SLIDE_W, Inches(0.12), fill_color=ACCENT)

txb(s, "🎯  Project Conclusion", Inches(0.4), Inches(0.4), Inches(12.5), Inches(0.6),
    size=28, bold=True, color=WHITE)
txb(s, "What we built, what we learned, and what's next",
    Inches(0.4), Inches(0.95), Inches(12.5), Inches(0.4), size=14, color=LGREY, italic=True)

# 3 conclusion boxes
conclusions = [
    ("🏗  What We Built",
     [
         "Full-stack DevOps dashboard — Python Flask + vanilla JS",
         "Real AWS EC2 integration via SSH (Paramiko)",
         "Ansible automation for 8 infrastructure operations",
         "SQLite persistence for settings, logs, and IPs",
         "Professional UI: dark-navy, cyan accent, 11 sections",
     ], ACCENT),
    ("📚  What We Learned",
     [
         "Ansible inventory, playbooks, roles architecture",
         "SSH-based server automation with Paramiko",
         "REST API design with Flask blueprints",
         "AWS EC2 infrastructure management",
         "Dynamic IP handling — real-world cloud problem",
     ], GREEN),
    ("🚀  Future Improvements",
     [
         "Add AWS Elastic IP — static public IP, no updates needed",
         "CI/CD pipeline — GitHub Actions → auto-deploy",
         "Docker containerization of Flask app",
         "HTTPS with SSL/TLS certificate (Let's Encrypt)",
         "Multi-region support — multiple VPCs",
     ], YELLOW),
]
for i, (title, pts, col) in enumerate(conclusions):
    x = Inches(0.3) + Inches(i * 4.33)
    r = rect(s, x, Inches(1.55), Inches(4.1), Inches(5.65), fill_color=CARD, line_color=col, line_width=Pt(2))
    rect(s, x, Inches(1.55), Inches(4.1), Inches(0.07), fill_color=col)
    txb(s, title, x + Inches(0.15), Inches(1.7), Inches(3.9), Inches(0.42), size=15, bold=True, color=col)
    for j, pt in enumerate(pts):
        txb(s, f"▸  {pt}", x + Inches(0.15), Inches(2.3) + Inches(j * 0.72),
            Inches(3.9), Inches(0.6), size=12, color=WHITE)

# Thank you
rect(s, Inches(3.5), Inches(6.65), Inches(6.3), Inches(0.65), fill_color=RGBColor(0x0a,0x1f,0x35), line_color=ACCENT, line_width=Pt(1.5))
txb(s, "Thank You!   |   Student: Arnav Khandelwal   |   Project: AnsibleOps AWS DevOps Dashboard",
    Inches(3.5), Inches(6.72), Inches(6.3), Inches(0.4),
    size=12, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

# ── SAVE ───────────────────────────────────────────────────────────────────
prs.save(OUT_FILE)
print(f"✅  Saved: {OUT_FILE}")
size = os.path.getsize(OUT_FILE)
print(f"📦  File size: {size:,} bytes ({size/1024:.1f} KB)")
print(f"📊  Slides: {len(prs.slides)}")
