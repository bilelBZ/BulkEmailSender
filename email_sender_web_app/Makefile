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

# Lancer l'application Flask
run:
	@echo "Lancement de l'application Flask..."
	$(PYTHON) app.py

# Nettoyer les fichiers temporaires
clean:
	@echo "Nettoyage des fichiers temporaires..."
	rm -rf __pycache__
	rm -rf uploads
	@echo "Nettoyage terminé."

# Afficher l'aide
help:
	@echo "\nUtilisation: make [commande]"
	@echo "\nCommandes disponibles:"
	@echo "  run      - Lance l'application."
	@echo "  clean    - Supprime les fichiers temporaires."
	@echo "  help     - Affiche cette aide.\n"