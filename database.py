import sqlite3
import pandas as pd
import numpy as np
import datetime
import os

DB_NAME = "inflation_bf_warehouse.db"

def init_db():
    """Initialise la connexion à la base de données et crée la table si elle n'existe pas."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prix_produits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            produit TEXT,
            prix_fcfa REAL,
            en_stock INTEGER,
            delai_reponse_ms INTEGER,
            source_url TEXT
        )
    ''')
    try:
        cursor.execute("ALTER TABLE prix_produits ADD COLUMN source_url TEXT")
    except:
        pass # La colonne existe déjà
    conn.commit()
    return conn

def check_if_data_exists(conn):
    """Vérifie si la base de données contient déjà des enregistrements."""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM prix_produits")
    count = cursor.fetchone()[0]
    return count > 0

def generate_historical_data(conn):
    """Génère 500 jours d'historique de prix pour 6 produits de première nécessité."""
    cursor = conn.cursor()
    cursor.execute("DELETE FROM prix_produits")
    
    catalogue = {
        "riz": {"nom": "Riz (Sac de 25kg)", "prix_min": 11000, "prix_max": 13500},
        "sucre": {"nom": "Sucre (Sac de 50kg)", "prix_min": 18000, "prix_max": 22000},
        "huile": {"nom": "Huile végétale (Bidon 20L)", "prix_min": 15000, "prix_max": 19000},
        "farine": {"nom": "Farine de blé (Sac 50kg)", "prix_min": 16000, "prix_max": 20000},
        "lait": {"nom": "Lait en poudre (Carton 10kg)", "prix_min": 25000, "prix_max": 30000},
        "mais": {"nom": "Maïs local (Sac 100kg)", "prix_min": 12000, "prix_max": 16000}
    }
    
    for _, prod_info in catalogue.items():
        base_price = prod_info['prix_min']
        tendance = 0
        produit_nom = prod_info['nom']
        
        for i in range(500, 0, -1):
            date_record = datetime.datetime.now() - datetime.timedelta(days=i)
            # Ajout d'une tendance inflationniste mathématique + bruit aléatoire
            tendance += np.random.normal(0.5, 2.0)
            prix_simule = base_price + tendance + np.random.normal(0, 150)
            
            # Injection d'anomalies (Spéculation ponctuelle ou crise)
            if np.random.random() < 0.03: 
                prix_simule += np.random.randint(1500, 3000)
                
            # Génération d'une vraie quantité en stock (ex: 50, 100 articles)
            en_stock = int(np.random.randint(10, 500)) if np.random.random() > 0.15 else 0 # 15% de rupture de stock réseau
            delai_reponse = int(np.random.normal(500, 100))
            
            # Formule d'insertion classique
            cursor.execute('''
                INSERT INTO prix_produits (date, produit, prix_fcfa, en_stock, delai_reponse_ms)
                VALUES (?, ?, ?, ?, ?)
            ''', (date_record.isoformat(), produit_nom, round(prix_simule, 2), en_stock, abs(delai_reponse)))
            
    conn.commit()

def save_new_data(conn, scraper_data):
    """Sauvegarde le fruit d'une extraction (web scraping) du jour-J dans SQLite"""
    df = pd.DataFrame([scraper_data])
    # Convert bool to int for SQLite
    df['en_stock'] = df['en_stock'].astype(int) 
    df.to_sql('prix_produits', conn, if_exists='append', index=False)
    conn.commit()

def load_data(conn):
    """Charge l'ensemble des données formattées pour le Machine Learning"""
    df = pd.read_sql_query("SELECT * FROM prix_produits ORDER BY date ASC", conn)
    df['date'] = pd.to_datetime(df['date'])
    df.set_index('date', inplace=True)
    # Assurez-vous que les index ne sont pas dupliqués par sécurité
    df = df[~df.index.duplicated(keep='last')]
    return df
