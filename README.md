# Analyse de l'Inflation au Burkina Faso (SOC) 🇧🇫

Ce projet est un "Centre Opérationnel de Sécurité" (SOC) conçu pour surveiller, analyser et prédire l'inflation des produits de première nécessité au Burkina Faso. Il a été développé dans le cadre de la soutenance de projet de **MARANGA NEIMA**.

Le système extrait les prix en temps réel depuis les plateformes d'e-commerce locales, les stocke dans un entrepôt de données (Data Warehouse), puis utilise l'Intelligence Artificielle (Machine Learning) pour détecter les anomalies (spéculation) et prédire les tendances futures des prix.

---

## 🚀 Fonctionnalités Principales

* **Web Scraping en Temps Réel** : Collecte automatisée et continue des prix en ligne via un robot d'extraction s'exécutant en arrière-plan (Daemon).
* **Entrepôt de Données Centralisé** : Sauvegarde historisée et sécurisée de l'ensemble des données capturées (SQLite3).
* **Détection d'Anomalies (IA)** : Utilisation de l'algorithme *Isolation Forest* pour repérer instantanément les pics de prix inhabituels ou les comportements spéculatifs.
* **Prédiction des Prix (IA)** : Modélisation des séries temporelles via *ARIMA* pour anticiper l'évolution des prix sur une période de 7 à 90 jours.
* **Dashboard Interactif** : Interface utilisateur riche, moderne (Dark Mode) et réactive pour visualiser les indicateurs, les graphiques et contrôler le système en direct.

---

## 🛠️ Architecture et Technologies

Ce projet adopte une architecture modulaire et utilise les technologies suivantes :

* **Langage** : Python 3.9+
* **Interface Utilisateur (Frontend)** : Streamlit
* **Base de Données** : SQLite3
* **Manipulation de Données** : Pandas & Numpy
* **Machine Learning** : Scikit-Learn (Isolation Forest) & Statsmodels (ARIMA)
* **Collecte de Données (Scraping)** : Requests & BeautifulSoup4
* **Visualisation** : Matplotlib & Seaborn

---

## ⚙️ Installation et Configuration

Pour exécuter ce projet en local, suivez les étapes ci-dessous :

### 1. Cloner le dépôt et se placer dans le répertoire
```bash
git clone <URL_DU_DEPOT>
cd NEIMA
```

### 2. Créer un environnement virtuel (Recommandé)
```bash
python -m venv venv
```

* **Activation sur Windows :**
  ```bash
  venv\Scripts\activate
  ```
* **Activation sur macOS / Linux :**
  ```bash
  source venv/bin/activate
  ```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

---

## 🏃‍♂️ Exécution du Serveur (Dashboard)

Une fois l'installation terminée, démarrez l'application web avec la commande suivante :

```bash
streamlit run app.py
```

Le serveur démarrera et ouvrira automatiquement le tableau de bord dans votre navigateur web par défaut (généralement sur le port `8501`).

---

## 📂 Structure du Projet

* `app.py` : Point d'entrée de l'application et interface Streamlit.
* `scraper.py` : Module de collecte de données sur internet.
* `database.py` : Gestion de l'entrepôt de données SQLite.
* `machine_learning.py` : Logique IA pour la détection d'anomalies (Isolation Forest) et la prédiction (ARIMA).
* `inflation_bf_warehouse.db` : Base de données locale (générée automatiquement au premier lancement).
* `generate_*.py` : Scripts de génération de rapports et documents de présentation pour la soutenance.
* `documentation_projet.md` : Documentation technique détaillée de l'implémentation logique de A à Z.

---

**Auteur :** MARANGA NEIMA
