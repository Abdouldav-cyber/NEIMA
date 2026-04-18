# Utiliser l'image Python minimale officiellement recommandée pour la production
FROM python:3.10-slim

# Définir le répertoire de travail dans le conteneur
WORKDIR /app

# Mettre à jour les paquets système nécessaires pour compiler le C de certaines libs ML
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    && rm -rf /var/lib/apt/lists/*

# Copier uniquement le fichier des dépendances d'abord (pour profiter du système de cache Docker)
COPY requirements.txt .

# Installer les dépendances
RUN pip install --no-cache-dir -r requirements.txt

# Copier le reste du code source
COPY . .

# Exposer le port par défaut de Streamlit
EXPOSE 8501

# Santé du conteneur
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Lancer l'application web Streamlit
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
