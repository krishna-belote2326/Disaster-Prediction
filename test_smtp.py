"""
test_smtp.py
------------
Quick standalone test for the SMTP email alert.
Run from the project root:
    python test_smtp.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from email_alert import send_flood_alert, SMTP_USER, SMTP_PASSWORD

print("=" * 60)
print("  Flood Alert SMTP Test")
print("=" * 60)
print(f"  SMTP User    : {SMTP_USER}")
print(f"  App Password : {'*' * len(SMTP_PASSWORD)} ({len(SMTP_PASSWORD)} chars)")
print("=" * 60)

if len(SMTP_PASSWORD) != 16:
    print(f"\n[WARN] Expected 16-char app password, got {len(SMTP_PASSWORD)}.")
    print("   Check SMTP_APP_PASSWORD in your .env file.\n")

recipient = input("Enter recipient email (or press Enter to use sender): ").strip()
if not recipient:
    recipient = SMTP_USER

print(f"\n>>  Sending test flood alert to {recipient} ...")

result = send_flood_alert(
    recipient_email = recipient,
    recipient_name  = "Test User",
    risk_level      = "High",
    probability     = 0.82,
    location        = "Mumbai, India (TEST)",
    features        = {
        "CoastalVulnerability"       : 12,
        "DamsQuality"                : 3,
        "DeterioratingInfrastructure": 11,
        "Watersheds"                 : 4,
        "Landslides"                 : 9,
    },
)

print()
if result["success"]:
    print("[OK] Email sent successfully! Check your inbox.")
else:
    print(f"[FAIL] {result['error']}")
