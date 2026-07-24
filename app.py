import os
import re
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "temporary-test-secret-key")


def is_allowed_email(email):
    email = (email or "").strip().lower()

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False

    # For this test, only allow USP staff/student email addresses
    return email.endswith("@usp.ac.fj")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/send-test-email", methods=["POST"])
def send_test_email():
    gmail_user = os.getenv("GMAIL_USER")
    gmail_app_password = os.getenv("GMAIL_APP_PASSWORD")
    test_access_code = os.getenv("TEST_ACCESS_CODE", "")

    to_email = (request.form.get("to_email") or "").strip()
    entered_code = (request.form.get("access_code") or "").strip()

    if not gmail_user:
        flash("GMAIL_USER is missing.")
        return redirect(url_for("home"))

    if not gmail_app_password:
        flash("GMAIL_APP_PASSWORD is missing.")
        return redirect(url_for("home"))

    if test_access_code and entered_code != test_access_code:
        flash("Invalid access code.")
        return redirect(url_for("home"))

    if not is_allowed_email(to_email):
        flash("Please enter a valid USP email address ending with @usp.ac.fj.")
        return redirect(url_for("home"))

    msg = EmailMessage()
    msg["Subject"] = "MMMS Email Notification Test"
    msg["From"] = gmail_user
    msg["To"] = to_email
    msg.set_content(
        "This is a test email from the MMMS email notification test app.\n\n"
        "If this email is received, the email pathway is working.\n\n"
        "This same approach can later be adapted for MMMS mentor-mentee activity notifications."
    )

    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as smtp:
            smtp.starttls()
            smtp.login(gmail_user, gmail_app_password)
            smtp.send_message(msg)

        flash(f"Email sent successfully to {to_email}")

    except Exception as e:
        flash(f"Email failed: {str(e)}")

    return redirect(url_for("home"))


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
