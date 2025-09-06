.PHONY: install run clean help

# Utilise le venv du répertoire parent
VENV_DIR = ../venv
PYTHON = $(VENV_DIR)/bin/python
PIP = $(VENV_DIR)/bin/pip

# Commande par défaut
all: help

# Installer les dépendances (géré par le Makefile racine)
install:
	@echo "Pour installer les dépendances, exécutez 'make install' depuis le répertoire racine."

# Lancer le scraper
run:
	@echo "Lancement du scraper d'emails..."
	$(PYTHON) email_extractor.py

# Nettoyer les fichiers temporaires
clean:
	@echo "Nettoyage des fichiers temporaires..."
	rm -rf __pycache__
	rm -f found_emails.csv
	@echo "Nettoyage terminé."

# Afficher l'aide
help:
	@echo "\nUtilisation: make [commande]"
	@echo "\nCommandes disponibles:"
	@echo "  run      - Lance le script d'extraction."
	@echo "  clean    - Supprime les fichiers générés."
	@echo "  help     - Affiche cette aide.\n"