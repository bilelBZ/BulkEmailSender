import requests
from bs4 import BeautifulSoup
import re
import time
from urllib.parse import urljoin, urlparse

def find_emails_in_text(text):
    # Regex pour trouver les emails
    # Gère les formats info@domain.com, info[at]domain.com, info(at)domain.com
    email_pattern = re.compile(r'[a-zA-Z0-9._%+-]+(?:@|\[at\]|\(at\))[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
    emails = set(email_pattern.findall(text))
    # Nettoyer les emails trouvés (remplacer [at] ou (at) par @)
    cleaned_emails = set()
    for email in emails:
        cleaned_emails.add(email.replace('[at]', '@').replace('(at)', '@'))
    return list(cleaned_emails)

def get_page_content(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Lève une exception pour les codes d'erreur HTTP
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"Erreur lors de la récupération de {url}: {e}")
        return None

def extract_emails_from_website(base_url):
    found_emails = set()
    visited_urls = set()
    urls_to_visit = [base_url]

    # Liste des chemins courants pour les pages de contact
    contact_paths = ['/contact', '/contact-us', '/about', '/about-us', '/team', '/equipe']

    # Tenter de trouver des pages de contact en premier
    for path in contact_paths:
        contact_url = urljoin(base_url, path)
        if contact_url not in visited_urls:
            print(f"Tentative de scraping de la page de contact: {contact_url}")
            html_content = get_page_content(contact_url)
            if html_content:
                soup = BeautifulSoup(html_content, 'html.parser')
                text = soup.get_text()
                emails = find_emails_in_text(text)
                if emails:
                    found_emails.update(emails)
                    print(f"  Emails trouvés sur {contact_url}: {emails}")
                visited_urls.add(contact_url)
                time.sleep(1) # Pause pour éviter de surcharger le serveur

    # Si aucun email n'est trouvé sur les pages de contact, ou si elles n'existent pas, scraper la page d'accueil
    if not found_emails and base_url not in visited_urls:
        print(f"Scraping de la page d'accueil: {base_url}")
        html_content = get_page_content(base_url)
        if html_content:
            soup = BeautifulSoup(html_content, 'html.parser')
            text = soup.get_text()
            emails = find_emails_in_text(text)
            if emails:
                found_emails.update(emails)
                print(f"  Emails trouvés sur {base_url}: {emails}")
            visited_urls.add(base_url)

    return list(found_emails)

if __name__ == "__main__":
    # --- Liste des URLs des chasseurs de têtes ---
    # Remplacez ceci par votre propre liste de sites web
    websites = [
        "https://www.advergy.de",
        "https://aimsinternational.com",
        "https://www.alexanderhughes.com",
        "https://www.alhambra-international.com",
        "https://www.alten-germany.de/en/",
        "https://www.amadeus-fire.de",
        "https://www.approachpeople.com",
        "https://www.aristo-group.com",
        "https://www.biber-associates.de",
        "https://www.boyden.com",
        "https://www.careerteam.de",
        "https://www.cribb.de",
        "https://www.darwinrecruitment.com",
        "https://www.deininger.de",
        "https://www.dhrglobal.com",
        "https://www.dis-ag.com",
        "https://www.dsjglobal.com",
        "https://www.egonzehnder.com",
        "https://eoexecutives.com",
        "https://www.epmscientific.com",
        "https://www.eurolondon.com",
        "https://www.experis.de",
        "https://www.frankgroup.com",
        "https://www.glasford.com",
        "https://www.glow-careers.de",
        "https://www.harveynash.com/de",
        "https://www.hays.de",
        "https://head-gate.de",
        "https://www.heads.eu",
        "https://www.heidrick.com",
        "https://www.herboldfischer.com",
        "https://i-potentials.de/en/",
        "https://www.iesf.com",
        "https://www.iicpartners.com",
        "https://www.iventa.eu",
        "https://www.kienbaum.com",
        "https://www.knaisch-consulting.de",
        "https://www.kornferry.com",
        "https://www.liebich-partner.de",
        "https://www.mercuriurval.com",
        "https://www.meyheadhunter.de",
        "https://www.michaelpage.de",
        "https://www.msc-headhunters.com",
        "https://www.odgersberndtson.com",
        "https://www.optares.de",
        "https://www.paltron.com",
        "https://www.prcc-personal.de",
        "https://www.robertwalters.de",
        "https://www.russellreynolds.com",
        "https://www.senator-partners.de",
        "https://www.signium.com",
        "https://www.spencerstuart.com",
        "https://www.stantonchase.com",
        "https://www.teksystems.com",
        "https://www.themagroup.eu",
        "https://www.transearch.com",
        "https://www.wtsenergy.com",
        "https://www.xellento.de"
    ]

    all_found_emails = set()

    print("\n--- Début de l'extraction des emails ---")
    for website_url in websites:
        print(f"\nTraitement du site: {website_url}")
        emails = extract_emails_from_website(website_url)
        if emails:
            all_found_emails.update(emails)
        time.sleep(2) # Pause entre chaque site pour être poli et éviter les blocages

    print("\n--- Emails trouvés ---")
    if all_found_emails:
        for email in all_found_emails:
            print(email)
    else:
        print("Aucun email trouvé.")
    print("----------------------")

    # Optionnel: Enregistrer les emails dans un fichier CSV
    if all_found_emails:
        with open("found_emails.csv", "w", encoding="utf-8") as f:
            for email in all_found_emails:
                f.write(email + "\n")
        print("Emails enregistrés dans found_emails.csv")