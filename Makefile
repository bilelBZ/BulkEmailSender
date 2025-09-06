.PHONY: all help install clean web-run web-clean scraper-run scraper-clean

# Définir les répertoires des sous-projets
WEB_APP_DIR = email_sender_web_app
SCRAPER_DIR = email_extractor
VENV_DIR = venv

# --- Commandes Globales ---
all: help

help:
	@echo "Usage: make <command>"
	@echo "\nGlobal:"
	@echo "  install      - Crée un environnement virtuel et installe toutes les dépendances."
	@echo "  clean        - Supprime l'environnement virtuel et les fichiers temporaires."
	@echo "\nApplication Web (email_sender_web_app):"
	@echo "  web-run      - Lance l'application web."
	@echo "  web-clean    - Nettoie le projet de l'application web."
	@echo "\nScraper d'E-mails (email_extractor):"
	@echo "  scraper-run  - Lance le scraper d'e-mails."
	@echo "  scraper-clean - Nettoie le projet du scraper."

# --- Configuration de l'Environnement ---
install: $(VENV_DIR)/bin/activate

$(VENV_DIR)/bin/activate:
	@echo "--- Création de l'environnement virtuel ---"
	python3 -m venv $(VENV_DIR)
	@echo "--- Installation de toutes les dépendances ---"
	$(VENV_DIR)/bin/pip install -r requirements.txt
	@touch $(VENV_DIR)/bin/activate

clean:
	@echo "--- Nettoyage du projet ---"
	rm -rf $(VENV_DIR)
	$(MAKE) -C $(WEB_APP_DIR) clean
	$(MAKE) -C $(SCRAPER_DIR) clean
	@echo "Projet nettoyé."

# --- Commandes de l'Application Web ---
web-run:
	@echo "--- Lancement de l'application web ---"
	@$(MAKE) -C $(WEB_APP_DIR) run

web-clean:
	@echo "--- Nettoyage de l'application web ---"
	@$(MAKE) -C $(WEB_APP_DIR) clean

# --- Commandes du Scraper d'E-mails ---
scraper-run:
	@echo "--- Lancement du scraper ---"
	@$(MAKE) -C $(SCRAPER_DIR) run

scraper-clean:
	@echo "--- Nettoyage du scraper ---"
	@$(MAKE) -C $(SCRAPER_DIR) clean
