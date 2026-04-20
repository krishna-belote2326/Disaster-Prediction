"""
backend/email_alert.py
----------------------
SMTP email alert module for the Flood Prediction system.

Reads credentials from the project-root .env file and sends
HTML-formatted flood risk alert emails via Gmail SMTP.

Notes:
  - Gmail App Passwords are 16 characters; spaces in the .env value
    are stripped automatically before login.
  - A 15-second socket timeout prevents the call from hanging.
  - Tries STARTTLS (port 587) first; falls back to SSL (port 465).
"""

import os
import socket
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text    import MIMEText
from datetime           import datetime
from dotenv             import load_dotenv

# ── Load .env from project root (one level above backend/) ──────────────────
_ENV_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env"))
load_dotenv(_ENV_PATH)

log = logging.getLogger(__name__)

# ── SMTP Settings ────────────────────────────────────────────────────────────
SMTP_HOST      = os.getenv("SMTP_HOST",        "smtp.gmail.com")
SMTP_PORT      = int(os.getenv("SMTP_PORT",    "587"))
SMTP_USER      = os.getenv("SMTP_USER",        "")
# Gmail app passwords are shown with spaces ("xxxx xxxx xxxx xxxx") but
# the actual 16-char token has no spaces — strip them automatically.
SMTP_PASSWORD  = os.getenv("SMTP_APP_PASSWORD", "").replace(" ", "")
FROM_EMAIL     = os.getenv("ALERT_FROM_EMAIL",  SMTP_USER)
FROM_NAME      = os.getenv("ALERT_FROM_NAME",   "Flood Alert System")

# Network timeout (seconds) to prevent SMTP calls hanging indefinitely
SMTP_TIMEOUT   = 15

# ── Risk colour map ───────────────────────────────────────────────────────────
_RISK_COLOURS = {
    "Low":       ("#10b981", "#d1fae5"),   # green
    "Moderate":  ("#f59e0b", "#fef3c7"),   # amber
    "High":      ("#f97316", "#ffedd5"),   # orange
    "Very High": ("#ef4444", "#fee2e2"),   # red
}


# ─────────────────────────────────────────────────────────────────────────────
def _build_html(
    recipient_name: str,
    risk_level:     str,
    probability:    float,
    location:       str,
    features:       dict,
) -> str:
    """Return a rich HTML email body."""

    accent, light_bg = _RISK_COLOURS.get(risk_level, ("#6366f1", "#ede9fe"))
    pct               = round(probability * 100, 1)
    timestamp         = datetime.now().strftime("%B %d, %Y  %H:%M IST")

    # Build feature rows
    feature_rows = ""
    for key, val in features.items():
        label = key.replace("_", " ").replace("DamsQuality", "Dams Quality") \
                   .replace("DeterioratingInfrastructure", "Deteriorating Infrastructure") \
                   .replace("CoastalVulnerability", "Coastal Vulnerability")
        feature_rows += f"""
        <tr>
          <td style="padding:8px 12px;color:#64748b;font-size:13px;">{label}</td>
          <td style="padding:8px 12px;text-align:right;font-weight:700;
                     color:#1e293b;font-size:13px;">{val}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Flood Risk Alert</title></head>
<body style="margin:0;padding:0;background:#f1f5f9;font-family:'Segoe UI',Arial,sans-serif;">

<!-- WRAPPER -->
<table width="100%" cellpadding="0" cellspacing="0" style="background:#f1f5f9;padding:32px 0;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0"
       style="background:#ffffff;border-radius:16px;overflow:hidden;
              box-shadow:0 4px 24px rgba(0,0,0,0.10);max-width:600px;width:100%;">

  <!-- HEADER BANNER -->
  <tr>
    <td style="background:linear-gradient(135deg,{accent},{accent}cc);
               padding:36px 40px;text-align:center;">
      <div style="font-size:40px;margin-bottom:8px;">🌊</div>
      <h1 style="margin:0;color:#ffffff;font-size:26px;font-weight:800;
                 letter-spacing:-0.5px;">Flood Risk Alert</h1>
      <p style="margin:6px 0 0;color:rgba(255,255,255,0.85);font-size:14px;">
        Autonomous Disaster Prediction System
      </p>
    </td>
  </tr>

  <!-- RISK BADGE -->
  <tr>
    <td style="background:{light_bg};padding:28px 40px;text-align:center;
               border-bottom:2px solid {accent}33;">
      <p style="margin:0 0 6px;font-size:12px;font-weight:700;letter-spacing:2px;
                text-transform:uppercase;color:{accent};">Risk Level</p>
      <p style="margin:0;font-size:48px;font-weight:900;color:{accent};
                line-height:1;">{risk_level}</p>
      <p style="margin:8px 0 0;font-size:22px;font-weight:700;color:#334155;">
        {pct}% Flood Probability
      </p>
    </td>
  </tr>

  <!-- BODY -->
  <tr>
    <td style="padding:32px 40px;">

      <p style="margin:0 0 20px;color:#334155;font-size:15px;line-height:1.6;">
        Dear <strong>{recipient_name}</strong>,
      </p>
      <p style="margin:0 0 24px;color:#475569;font-size:14px;line-height:1.7;">
        Our AI prediction engine has detected a <strong style="color:{accent};">{risk_level} flood risk</strong>
        for the monitored area. Please review the analysis below and take appropriate action.
      </p>

      <!-- Location / Time -->
      <table width="100%" cellpadding="0" cellspacing="0"
             style="background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;
                    margin-bottom:24px;">
        <tr>
          <td style="padding:14px 16px;border-right:1px solid #e2e8f0;">
            <p style="margin:0 0 2px;font-size:11px;color:#94a3b8;text-transform:uppercase;
                      font-weight:700;letter-spacing:1px;">Location</p>
            <p style="margin:0;font-size:14px;font-weight:700;color:#1e293b;">{location}</p>
          </td>
          <td style="padding:14px 16px;">
            <p style="margin:0 0 2px;font-size:11px;color:#94a3b8;text-transform:uppercase;
                      font-weight:700;letter-spacing:1px;">Timestamp</p>
            <p style="margin:0;font-size:14px;font-weight:700;color:#1e293b;">{timestamp}</p>
          </td>
        </tr>
      </table>

      <!-- Feature Parameters -->
      <p style="margin:0 0 10px;font-size:13px;font-weight:700;color:#64748b;
                text-transform:uppercase;letter-spacing:1px;">Input Parameters</p>
      <table width="100%" cellpadding="0" cellspacing="0"
             style="background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;
                    margin-bottom:28px;overflow:hidden;">
        {feature_rows}
      </table>

      <!-- Action Banner for High+ risk -->
      {"" if risk_level in ("Low", "Moderate") else f'''
      <table width="100%" cellpadding="0" cellspacing="0"
             style="background:{light_bg};border:1.5px solid {accent};
                    border-radius:10px;margin-bottom:24px;">
        <tr>
          <td style="padding:16px 20px;font-size:14px;color:#1e293b;line-height:1.6;">
            ⚠️ <strong>Immediate action recommended.</strong><br>
            Evacuate low-lying areas, deploy flood barriers, and alert local emergency services.
          </td>
        </tr>
      </table>'''}

      <hr style="border:none;border-top:1px solid #e2e8f0;margin:0 0 24px;">

      <p style="margin:0;font-size:12px;color:#94a3b8;line-height:1.6;text-align:center;">
        This alert was generated automatically by the <strong>Disaster Prediction AI System</strong>.<br>
        Do not reply to this email &nbsp;|&nbsp; Model: Random Forest &nbsp;|&nbsp; Confidence: {pct}%
      </p>

    </td>
  </tr>

  <!-- FOOTER -->
  <tr>
    <td style="background:#0f172a;padding:20px 40px;text-align:center;">
      <p style="margin:0;font-size:12px;color:#475569;">
        © 2026 Disaster Prediction System &nbsp;·&nbsp; Powered by Agentic AI
      </p>
    </td>
  </tr>

</table>
</td></tr>
</table>
</body>
</html>"""


# ─────────────────────────────────────────────────────────────────────────────
def send_flood_alert(
    recipient_email: str,
    recipient_name:  str,
    risk_level:      str,
    probability:     float,
    location:        str  = "Monitored Region",
    features:        dict = None,
) -> dict:
    """
    Send an HTML flood-risk alert email.

    Returns:
        {"success": True}  on success
        {"success": False, "error": "<message>"}  on failure
    """
    if not SMTP_USER or not SMTP_PASSWORD:
        msg = "SMTP credentials not configured in .env"
        log.error(msg)
        return {"success": False, "error": msg}

    try:
        html_body = _build_html(
            recipient_name = recipient_name or "User",
            risk_level     = risk_level,
            probability    = probability,
            location       = location,
            features       = features or {},
        )

        msg_obj = MIMEMultipart("alternative")
        msg_obj["Subject"] = f"🌊 Flood Risk Alert – {risk_level} Risk Detected"
        msg_obj["From"]    = f"{FROM_NAME} <{FROM_EMAIL}>"
        msg_obj["To"]      = recipient_email

        # Plain-text fallback
        plain = (
            f"Flood Risk Alert\n"
            f"Risk Level : {risk_level}\n"
            f"Probability: {round(probability*100,1)}%\n"
            f"Location   : {location}\n"
            f"Time       : {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
        )
        msg_obj.attach(MIMEText(plain, "plain"))
        msg_obj.attach(MIMEText(html_body, "html"))

        sent = False

        # ── Attempt 1: STARTTLS on port 587 ──────────────────────────────────
        try:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=SMTP_TIMEOUT) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.sendmail(FROM_EMAIL, [recipient_email], msg_obj.as_string())
            sent = True
            log.info("Flood alert sent via STARTTLS → %s (%s)", recipient_email, risk_level)
        except (smtplib.SMTPException, socket.timeout, OSError) as starttls_err:
            log.warning("STARTTLS failed (%s), trying SSL on port 465…", starttls_err)

        # ── Attempt 2: SSL on port 465 ────────────────────────────────────────
        if not sent:
            with smtplib.SMTP_SSL(SMTP_HOST, 465, timeout=SMTP_TIMEOUT) as server:
                server.ehlo()
                server.login(SMTP_USER, SMTP_PASSWORD)
                server.sendmail(FROM_EMAIL, [recipient_email], msg_obj.as_string())
            log.info("Flood alert sent via SSL → %s (%s)", recipient_email, risk_level)

        return {"success": True}

    except smtplib.SMTPAuthenticationError:
        err = (
            "SMTP authentication failed.\n"
            "Make sure you are using a Gmail App Password (not your account password).\n"
            "Generate one at: https://myaccount.google.com/apppasswords\n"
            "Also ensure 2-Step Verification is enabled on your Google Account."
        )
        log.error(err)
        return {"success": False, "error": err}
    except (socket.timeout, TimeoutError):
        err = "SMTP connection timed out – check your network / firewall on port 587 and 465."
        log.error(err)
        return {"success": False, "error": err}
    except smtplib.SMTPException as e:
        log.error("SMTP error: %s", e)
        return {"success": False, "error": str(e)}
    except Exception as e:
        log.exception("Unexpected error sending flood alert")
        return {"success": False, "error": str(e)}
