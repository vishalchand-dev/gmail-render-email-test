import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, flash

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "temporary-test-secret-key")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/send-test-email", methods=["POST"])
def send_test_email():
    gmail_user = os.getenv("GMAIL_USER")
    gmail_app_password = os.getenv("GMAIL_APP_PASSWORD")
    to_email = os.getenv("TO_EMAIL", "vishal.chand@usp.ac.fj")

    if not gmail_user:
        flash("GMAIL_USER is missing.")
        return redirect(url_for("home"))

    if not gmail_app_password:
        flash("GMAIL_APP_PASSWORD is missing.")
        return redirect(url_for("home"))

    msg = EmailMessage()
    msg["Subject"] = "MMMS Render Gmail SMTP Test"
    msg["From"] = gmail_user
    msg["To"] = to_email
    msg.set_content(
        "This is a test email from the separate Render test app.\n\n"
        "If this email is received, Gmail SMTP is working from Render.\n\n"
        "Later, this can be adapted for MMMS notifications."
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
