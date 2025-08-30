# app.py
import os
import logging
import random
from datetime import datetime
from flask import Flask, request, render_template, redirect, url_for, session

app = Flask(__name__)
# Set SECRET_KEY in Render environment variables; fallback for local dev only
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-for-local")

# log to stdout (Render collects these logs)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

def mask_card(number):
    s = "".join(number.split())
    return ("**** **** **** " + s[-4:]) if len(s) >= 4 else "****"

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "<no-name>")
        cardnumber = request.form.get("cardnumber", "")
        expiry = request.form.get("expiry", "")
        # IMPORTANT: do NOT store or log CVV
        masked = mask_card(cardnumber)

        # Log only masked details for demo
        logging.info("DEMO_PAYMENT SUBMITTED | name=%s | card=%s | expiry=%s", name, masked, expiry)

        # Create a demo confirmation code and store in session
        code = str(random.randint(100000, 999999))
        session["confirmation_code"] = code
        logging.info("DEMO_CONFIRMATION GENERATED | code=%s | for=%s", code, masked)

        return redirect(url_for("confirm"))

    return render_template("index.html")

@app.route("/confirm", methods=["GET", "POST"])
def confirm():
    if request.method == "POST":
        entered = request.form.get("code", "")
        if entered == session.get("confirmation_code"):
            logging.info("DEMO_CONFIRMATION SUCCESS")
            return render_template("success.html")
        else:
            logging.info("DEMO_CONFIRMATION FAILED | entered=%s", entered)
            return render_template("failed.html")
    return render_template("confirm.html")

if __name__ == "__main__":
    # local dev only; Render uses gunicorn to run in production
    app.run(host="0.0.0.0", port=5000, debug=True)
