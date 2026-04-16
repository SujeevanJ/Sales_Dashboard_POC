# send_test_emails.py
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from datetime import datetime

# ========================= CONFIG =========================
# Reads from the same .env you already use
load_dotenv()
GMAIL_USER = os.getenv("GMAIL_USER", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")

# The emails will be sent TO your own Gmail (so they appear in Sent Mail)
TO_EMAIL = GMAIL_USER
# =========================================================

def send_test_email(subject, body):
    if not GMAIL_USER or not GMAIL_APP_PASSWORD:
        print("❌ GMAIL_USER or GMAIL_APP_PASSWORD not set in .env")
        return False

    msg = MIMEMultipart()
    msg["From"] = GMAIL_USER
    msg["To"] = TO_EMAIL
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_USER, TO_EMAIL, msg.as_string())
        server.quit()
        print(f"✅ Sent: {subject}")
        return True
    except Exception as e:
        print(f"❌ Failed to send '{subject}': {e}")
        return False


def main():
    print("🚀 Sending 6 test emails for prototype testing...\n")
    
    test_emails = [
        ("Follow-up on Q2 Expansion Proposal – SE Controls",
         "Hi team,\n\nFollowing up on the proposal we sent for SE Controls Q2 expansion.\nPlease let me know your feedback.\n\nBest,\nSales Team"),

        ("Demo feedback and next steps – SE Controls",
         "The demo with SE Controls went very well. They loved the new dashboard features.\nNext step: schedule implementation call."),

        ("Enterprise Upgrade Deal – Acme Dynamics",
         "Hi,\n\nAttached is the proposal for Acme Dynamics enterprise upgrade.\nLooking forward to your approval."),

        ("Pricing discussion for expansion – Acme Dynamics",
         "Quick follow-up on pricing for the expansion project at Acme Dynamics."),

        ("Initial Pilot Project discussion – Beta Logistics",
         "Hi,\n\nReady to start the pilot project with Beta Logistics next month.\nPlease confirm availability."),

        ("Annual Renewal confirmation – Beta Logistics",
         "Confirming the annual renewal details for Beta Logistics."),
    ]

    for subject, body in test_emails:
        send_test_email(subject, body)

    print("\n🎉 All test emails sent!")
    print("Now go to your Streamlit dashboard → enable 'Use Real-Time Data' toggle")
    print("You should see these 6 emails in the 'Captured Interactions' table shortly.")


if __name__ == "__main__":
    main()