import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import csv
import os
import time
import uuid
from datetime import datetime

def send_email(
    sender_email,
    sender_password,
    receiver_email,
    subject,
    body,
    smtp_server,
    smtp_port,
    attachment_path=None
):
    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject

    message.attach(MIMEText(body, "html"))

    if attachment_path:
        try:
            with open(attachment_path, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {os.path.basename(attachment_path)}",
            )
            message.attach(part)
        except FileNotFoundError:
            print(f"Attention: Le fichier joint {attachment_path} n'a pas été trouvé pour {receiver_email}. L e-mail sera envoyé sans pièce jointe.")
        except Exception as e:
            print(f"Erreur lors de l'ajout de la pièce jointe {attachment_path} pour {receiver_email}: {e}. L e-mail sera envoyé sans pièce jointe.")

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, message.as_string())
        print(f"E-mail envoyé à {receiver_email}")
        return True
    except Exception as e:
        print(f"Erreur lors de l'envoi de l'e-mail à {receiver_email}: {e}")
        return False

def main():
    # --- Configuration (à définir via des variables d'environnement pour la sécurité) ---
    SENDER_EMAIL = 'bilelbz155@gmail.com'
    SENDER_PASSWORD = os.getenv("SENDER_PASSWORD","imai ttqv tzqf pwjo") # Mot de passe d'application si vous utilisez Gmail ou similaire
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com") # Exemple pour Gmail
    SMTP_PORT = int(os.getenv("SMTP_PORT", 465)) # Exemple pour Gmail (SSL)
    APP_BASE_URL = os.getenv("APP_BASE_URL", "http://127.0.0.1:5000")

    # --- Fichiers d'entrée ---
    RECEIVERS_CSV = "receivers.csv"
    SUBJECT_FILE = "subject.txt"
    BODY_FILE = "body.html"
    ATTACHMENT_FILE = os.getenv("ATTACHMENT_FILE") # Chemin vers le fichier joint (ex: "./cv.pdf")
    TRACKING_CSV = "sent_emails.csv"

    if not all([SENDER_EMAIL, SENDER_PASSWORD]):
        print("Erreur: Veuillez définir les variables d'environnement SENDER_EMAIL et SENDER_PASSWORD.")
        return

    # Lire l'objet
    try:
        with open(SUBJECT_FILE, "r", encoding="utf-8") as f:
            subject = f.read().strip()
    except FileNotFoundError:
        print(f"Erreur: Le fichier d'objet {SUBJECT_FILE} est introuvable.")
        return

    # Lire le corps de l'e-mail
    try:
        with open(BODY_FILE, "r", encoding="utf-8") as f:
            body = f.read()
    except FileNotFoundError:
        print(f"Erreur: Le fichier de corps {BODY_FILE} est introuvable.")
        return

    # Préparer le fichier de suivi
    tracking_file_exists = os.path.exists(TRACKING_CSV)

    # Lire les destinataires et envoyer les e-mails
    try:
        with open(RECEIVERS_CSV, "r", encoding="utf-8") as csvfile, \
             open(TRACKING_CSV, "a", encoding="utf-8", newline="") as trackingfile:
            
            reader = csv.reader(csvfile)
            writer = csv.writer(trackingfile)

            if not tracking_file_exists:
                writer.writerow(["tracking_id", "recipient", "subject", "timestamp", "status", "opened_at", "clicks"])
            
            try:
                next(reader) # Sauter l'en-tête si présent
            except StopIteration:
                print("Le fichier des destinataires est vide.")
                return

            receivers_list = list(reader)
            total_receivers = len(receivers_list)

            for i, row in enumerate(receivers_list):
                if not row:
                    continue
                receiver_email = row[0].strip()
                if not receiver_email:
                    continue

                tracking_id = str(uuid.uuid4())
                
                # Ajouter le pixel de suivi au corps de l'e-mail
                tracking_pixel_url = f"{APP_BASE_URL}/track/open/{tracking_id}"
                body_with_tracking = body + f'<img src="{tracking_pixel_url}" width="1" height="1" alt="" style="display:none;">'

                print(f"Préparation de l'e-mail pour {receiver_email}...")
                success = send_email(
                    sender_email,
                    sender_password,
                    receiver_email,
                    subject,
                    body_with_tracking,
                    SMTP_SERVER,
                    SMTP_PORT,
                    ATTACHMENT_FILE
                )
                
                if success:
                    writer.writerow([tracking_id, receiver_email, subject, datetime.now().isoformat(), "sent", "", "0"])
                    if i < total_receivers - 1:
                        time.sleep(5)

    except FileNotFoundError:
        print(f"Erreur: Le fichier de destinataires {RECEIVERS_CSV} est introuvable.")
    except Exception as e:
        print(f"Une erreur inattendue est survenue: {e}")

if __name__ == "__main__":
    main()