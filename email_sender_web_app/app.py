# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_file
import os
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import csv
import io
import time
import uuid
from datetime import datetime

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16 MB limit

# Ensure the upload folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Path to the tracking file, assuming it's in the email_sender directory
SENT_EMAILS_CSV = os.path.join(os.path.dirname(__file__), '..', 'email_sender', 'sent_emails.csv')

def send_email_func(
    sender_email,
    sender_password,
    receiver_email,
    subject,
    body,
    smtp_server,
    smtp_port,
    attachment_data=None,
    attachment_filename=None,
    tracking_id=None
):
    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject

    # Add tracking pixel
    if tracking_id:
        APP_BASE_URL = os.getenv("APP_BASE_URL", "http://127.0.0.1:5000")
        tracking_pixel_url = f"{APP_BASE_URL}/track/open/{tracking_id}"
        body += f'<img src="{tracking_pixel_url}" width="1" height="1" alt="" style="display:none;">'

    message.attach(MIMEText(body, "html"))

    if attachment_data and attachment_filename:
        try:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment_data)
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                "attachment; filename={}".format(attachment_filename),
            )
            message.attach(part)
        except Exception as e:
            print("Erreur lors de l'ajout de la pièce jointe {} pour {}: {}. L'e-mail sera envoyé sans pièce jointe.".format(attachment_filename, receiver_email, e))

    context = ssl.create_default_context()
    try:
        if smtp_port == 465:
            server = smtplib.SMTP_SSL(smtp_server, smtp_port, context=context)
        elif smtp_port == 587:
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls(context=context)
        else:
            raise ValueError("Port SMTP non supporté. Utilisez 465 ou 587.")

        with server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, message.as_string())
        print("E-mail envoyé à {}".format(receiver_email))
        return True
    except Exception as e:
        print("Erreur lors de l'envoi de l'e-mail à {}: {}".format(receiver_email, e))
        return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send', methods=['POST'])
def send():
    sender_email = request.form.get('sender_email')
    sender_password = request.form.get('sender_password')
    smtp_server = request.form.get('smtp_server')
    smtp_port = int(request.form.get('smtp_port', 587))
    subject = request.form.get('subject')
    body = request.form.get('body')
    receivers_text = request.form.get('receivers_text')
    attachment_file = request.files.get('attachment')

    if not all([sender_email, sender_password, smtp_server, subject, body, receivers_text]):
        return jsonify(error="Veuillez remplir tous les champs requis."), 400

    receivers = [email.strip() for email in receivers_text.splitlines() if email.strip()]
    if not receivers:
        return jsonify(error="Veuillez fournir au moins une adresse e-mail de destinataire."), 400

    attachment_data = None
    attachment_filename = None
    if attachment_file:
        attachment_data = attachment_file.read()
        attachment_filename = attachment_file.filename

    # Prepare tracking file
    tracking_file_exists = os.path.exists(SENT_EMAILS_CSV)
    try:
        with open(SENT_EMAILS_CSV, "a", encoding="utf-8", newline="") as trackingfile:
            writer = csv.writer(trackingfile)
            if not tracking_file_exists:
                writer.writerow(["tracking_id", "recipient", "subject", "timestamp", "status", "opened_at", "clicks"])

            results = []
            for i, receiver_email in enumerate(receivers):
                tracking_id = str(uuid.uuid4())
                success = send_email_func(
                    sender_email,
                    sender_password,
                    receiver_email,
                    subject,
                    body,
                    smtp_server,
                    smtp_port,
                    attachment_data,
                    attachment_filename,
                    tracking_id=tracking_id
                )
                
                if success:
                    writer.writerow([tracking_id, receiver_email, subject, datetime.now().isoformat(), "sent", "", "0"])
                    results.append(f"Envoi à {receiver_email}: Succès")
                else:
                    results.append(f"Envoi à {receiver_email}: Échec")
                
                time.sleep(2)
    except IOError as e:
        return jsonify(error=f"Erreur d'écriture dans le fichier de suivi: {e}"), 500

    return jsonify(message=results)

@app.route('/track/open/<tracking_id>')
def track_open(tracking_id):
    pixel_path = os.path.join(app.static_folder, 'pixel.gif')
    # Create a 1x1 transparent GIF if it doesn't exist
    if not os.path.exists(pixel_path):
        with open(pixel_path, 'wb') as f:
            f.write(b'GIF89a\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;')

    if os.path.exists(SENT_EMAILS_CSV):
        try:
            rows = []
            with open(SENT_EMAILS_CSV, 'r', newline='') as f:
                reader = csv.reader(f)
                header = next(reader)
                rows.append(header)
                for row in reader:
                    if row[0] == tracking_id and row[4] == 'sent': # Check ID and ensure status is 'sent'
                        row[4] = 'opened' # Update status
                        row[5] = datetime.now().isoformat() # Update opened_at
                    rows.append(row)
            
            with open(SENT_EMAILS_CSV, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerows(rows)

        except (IOError, IndexError) as e:
            print(f"Error updating tracking file for {tracking_id}: {e}")

    return send_file(pixel_path, mimetype='image/gif')

@app.route('/dashboard')
def dashboard():
    data = []
    if os.path.exists(SENT_EMAILS_CSV):
        try:
            with open(SENT_EMAILS_CSV, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                data = sorted(list(reader), key=lambda x: x.get('timestamp', ''), reverse=True)
        except IOError as e:
            print(f"Error reading tracking file: {e}")
    return render_template('dashboard.html', emails=data)

if __name__ == '__main__':
    app.run(debug=True, port=5000)