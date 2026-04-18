import json
import uuid

def create_markdown_cell(source):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in source.split('\n')]
    }

def create_code_cell(source):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in source.split('\n')]
    }

notebook = {
    "cells": [],
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "codemirror_mode": {"name": "ipython", "version": 3},
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.8.0"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

# --------- Cell 1: Intro
intro_mk = """# Analyse de l'Inflation au Burkina Faso : Web Scraping & Machine Learning

## Problématique
Mesurer l'évolution du coût de la vie et des produits de première nécessité en temps réel grâce à l'analyse de données issues des plateformes e-commerce locales et mondiales impactant le marché burkinabè.

## Méthodologie
1. **Web Scraping** : Extraction des données tarifaires des principales denrées (Riz, Maïs, Huile, etc.) depuis des sites de e-commerce.
2. **Entrepôt de Données** : Stockage chronologique dans une base SQLite.
3. **Machine Learning** : 
   - **Isolation Forest** : Détection des anomalies tarifaires (chocs exogènes, pénuries, spéculation).
   - **ARIMA** : Analyse des séries temporelles pour calculer les tendances de l'inflation."""
notebook['cells'].append(create_markdown_cell(intro_mk))

# --------- Cell 2: Imports
imports_code = """import os
import sqlite3
import pandas as pd
import numpy as np
import datetime
import requests
from bs4 import BeautifulSoup

# Machine Learning
from sklearn.ensemble import IsolationForest
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_squared_error

# Visualisation
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['figure.figsize'] = (12, 6)"""
notebook['cells'].append(create_code_cell(imports_code))

# --------- Cell 3: Scraper Markdown
scraper_mk = """## 1. Robot d'Extraction (Web Scraping)
La fonction ci-dessous simule l'extraction de données sur une plateforme e-commerce africaine/burkinabè. 
En raison de la volatilité des architectures HTML des vrais sites, nous avons conçu une approche paramétrique. Lorsqu'un site est inaccessible ou bloque, le code utilise des données générées semi-aléatoirement mais représentatives."""
notebook['cells'].append(create_markdown_cell(scraper_mk))

# --------- Cell 4: Scraper Code
scraper_code = """class BurkinaECommerceScraper:
    def __init__(self, base_url="https://example-ouaga-market.bf"):
        self.base_url = base_url
        self.headers = {"User-Agent": "Mozilla/5.0"}
        
    def fetch_product_price(self, product_url, mock=False):
        \"\"\"Extrait le prix actuel d'un produit (ou simule s'il est hors ligne/bloqué).\"\"\"
        if mock:
            # Mode mock: simule l'extraction d'un prix de denrée (ex: Sac de Riz 25kg)
            return {"date": datetime.date.today(), "produit": "Riz 25kg", "prix_fcfa": np.random.randint(11000, 13500)}
            
        try:
            response = requests.get(self.base_url + product_url, headers=self.headers, timeout=5)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                # Ex selecteurs (à adapter avec le vrai site cible)
                title = soup.find('h1', class_='product-title').text.strip()
                price_str = soup.find('span', class_='price').text.replace('FCFA', '').replace(' ', '').strip()
                return {
                    "date": datetime.date.today(),
                    "produit": title,
                    "prix_fcfa": int(price_str)
                }
            else:
                print(f"Erreur HTTP HTTP {response.status_code} sur {product_url}")
                return None
        except Exception as e:
            print(f"Erreur d'extraction : {e}")
            return None

# Test du scraper en mode simulé
scraper = BurkinaECommerceScraper()
sample_data = scraper.fetch_product_price("/riz-25kg", mock=True)
print("Échantillon extrait :", sample_data)"""
notebook['cells'].append(create_code_cell(scraper_code))

# --------- Cell 5: Data Warehouse Markdown
dw_mk = """## 2. Entrepôt de Données (SQLite) et Génération d'Historique
Nous créons une base de données SQLite pour historiser le prix cible. 
Pour que nos modèles Machine Learning (Isolation Forest & ARIMA) aient suffisamment de matière (car le web scraping temps réel commence avec seulement 1 point de donnée aujourd'hui), nous allons **générer un an et demi de données historiques réalistes** pour le sac de riz de 25kg, en simulant la saisonnalité et une tendance à l'inflation."""
notebook['cells'].append(create_markdown_cell(dw_mk))

# --------- Cell 6: Data Warehouse Code
dw_code = """DB_NAME = "inflation_bf_warehouse.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prix_produits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            produit TEXT,
            prix_fcfa REAL
        )
    ''')
    conn.commit()
    return conn

# Générateur d'historique (18 mois en arrière)
def generate_historical_data(conn):
    dates = pd.date_range(end=datetime.date.today(), periods=500, freq='D')
    
    # Prix de base: 10000 FCFA
    base_price = 10000 
    
    # 1. Tendance d'inflation légère linéaire (+2 FCFA / jour = ~700 FCFA / an)
    trend = np.linspace(0, 1000, len(dates))
    
    # 2. Volatilité du marché (Saisonnalité & Bruit)
    seasonality = np.sin(np.linspace(0, 4*np.pi, len(dates))) * 500  # Périodes agricoles
    noise = np.random.normal(0, 150, len(dates))
    
    # 3. Anomalies (Pénuries, spéculation ou blocages frontières)
    anomalies = np.zeros(len(dates))
    anomalies[100:110] += 2500  # Choc il y a plus d'un an
    anomalies[400:405] += 3000  # Choc récent
    
    prices = base_price + trend + seasonality + noise + anomalies
    
    df_history = pd.DataFrame({'date': dates.strftime('%Y-%m-%d'), 'produit': 'Riz 25kg', 'prix_fcfa': prices})
    
    # Insérer en DB
    cursor = conn.cursor()
    cursor.execute("DELETE FROM prix_produits") # Réinitialiser pour la démo
    df_history.to_sql('prix_produits', conn, if_exists='append', index=False)
    conn.commit()
    print(f"{len(df_history)} enregistrements historiques insérés dans l'entrepôt SQLite.")

# Initialisation
conn = init_db()
generate_historical_data(conn)

# Chargement depuis l'entrepôt pour analyse
df = pd.read_sql_query("SELECT * FROM prix_produits ORDER BY date ASC", conn)
df['date'] = pd.to_datetime(df['date'])
df.set_index('date', inplace=True)
df.head()"""
notebook['cells'].append(create_code_cell(dw_code))

# --------- Cell 7: ML Isolation Forest
ml1_mk = """## 3. Détection des Anomalies Tarifaires avec Isolation Forest
Isolation Forest est idéal pour détecter les valeurs aberrantes. Dans notre cas, il signale les spéculations soudaines (prix anormalement élevé ou pénurie temporaire sur les plateformes e-commerce)."""
notebook['cells'].append(create_markdown_cell(ml1_mk))

# --------- Cell 8: ML Isolation Forest Code
ml1_code = """# Préparation des caractéristiques
X = df[['prix_fcfa']].values

# Configuration du modèle Isolation Forest (contamination = % estimé d'anomalies, ex: 5%)
iso_forest = IsolationForest(contamination=0.05, random_state=42)
df['anomalie'] = iso_forest.fit_predict(X)

# Les points 'normaux' valent 1, les 'anomalies' valent -1
anomalies_detectees = df[df['anomalie'] == -1]

# Visualisation des anomalies
plt.figure(figsize=(14, 6))
plt.plot(df.index, df['prix_fcfa'], label='Prix du Riz (25kg)', color='royalblue')
plt.scatter(anomalies_detectees.index, anomalies_detectees['prix_fcfa'], color='red', label='Anomalies (Prix spéculatifs)', zorder=5)

plt.title('Détection des anomalies de prix sur le marché e-commerce (Burkina Faso)', fontsize=16)
plt.ylabel('Prix (FCFA)')
plt.xlabel('Date')
plt.legend()
plt.tight_layout()
plt.show()"""
notebook['cells'].append(create_code_cell(ml1_code))

# --------- Cell 9: ML ARIMA
ml2_mk = """## 4. Prévision de l'Inflation avec ARIMA
ARIMA (Autoregressive Integrated Moving Average) nous permet d'analyser la série temporelle et de prévoir l'évolution du prix sur le court-moyen terme."""
notebook['cells'].append(create_markdown_cell(ml2_mk))

# --------- Cell 10: ML ARIMA Code
ml2_code = """# Nous allons nettoyer les anomalies détectées par l'Isolation Forest pour avoir un modèle de tendance pur
df_propre = df.copy()
# Remplacer les valeurs aberrantes par une interpolation linéaire temporelle
df_propre.loc[df_propre['anomalie'] == -1, 'prix_fcfa'] = np.nan
df_propre['prix_fcfa'] = df_propre['prix_fcfa'].interpolate(method='time')

# Modélisation ARIMA
# Paramètres p,d,q (à optimiser en prod. Ici: p=5, d=1, q=0 pour simplifier)
modele_arima = ARIMA(df_propre['prix_fcfa'], order=(5, 1, 0))
resultats_arima = modele_arima.fit()

# Prévision pour les 30 prochains jours
jours_a_predire = 30
prevision = resultats_arima.forecast(steps=jours_a_predire)

# Construction de l'index des futures dates (business days / tous les jours)
dates_futures = pd.date_range(start=df_propre.index[-1] + pd.Timedelta(days=1), periods=jours_a_predire, freq='D')
df_prevision = pd.Series(prevision.values, index=dates_futures)

# Visualisation Tendance et Prévision
plt.figure(figsize=(14, 6))
plt.plot(df_propre.index, df_propre['prix_fcfa'], label='Données observées et corrigées')
plt.plot(df_prevision.index, df_prevision, label=f'Prévisions ARIMA ({jours_a_predire} jours)', color='orange', linestyle='--')

plt.title('Prévision des Tendances de l\'Inflation sur les produits essentiels', fontsize=16)
plt.xlabel('Date')
plt.ylabel('Prix (FCFA)')
plt.legend()
plt.tight_layout()
plt.show()"""
notebook['cells'].append(create_code_cell(ml2_code))

with open('c:/Users/ASUS/Desktop/NEIMA/analyse_inflation_bf.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=2, ensure_ascii=False)
print("Notebook JSON généré avec succès!")
