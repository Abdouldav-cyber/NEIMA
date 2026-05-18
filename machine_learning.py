import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from statsmodels.tsa.arima.model import ARIMA
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams['figure.figsize'] = (12, 6)

def run_anomaly_detection(df, produit_nom="Denrée"):
    """
    Applique l'Isolation Forest sur l'historique des prix.
    Retourne la figure Matplotlib et le DataFrame marqué des anomalies.
    """
    # Copie pour ne pas modifier l'objet en cache de Streamlit
    df = df.copy()
    X = df[['prix_fcfa']].values

    iso_forest = IsolationForest(contamination=0.05, random_state=42)
    df['anomalie'] = iso_forest.fit_predict(X)

    anomalies_detectees = df[df['anomalie'] == -1]

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df.index, df['prix_fcfa'], label=f'Prix Observé ({produit_nom})', color='royalblue')
    
    # Marquer les points rouges
    ax.scatter(anomalies_detectees.index, anomalies_detectees['prix_fcfa'], 
               color='red', label='Anomalies Détectées (Spéculation/Pénurie)', zorder=5, s=60)

    ax.set_title('Détection des Anomalies de Prix (Isolation Forest)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Prix (FCFA)')
    ax.set_xlabel('Date')
    ax.legend(loc="upper left")
    plt.tight_layout()
    
    compte_anomalies = len(anomalies_detectees)
    
    return fig, df, compte_anomalies

def run_inflation_forecast(df, jours_a_predire=30, produit_nom="Denrée"):
    """
    Sépare le bruit (anomalies) du vrai signal et prédit l'inflation avec ARIMA.
    """
    # Nettoyage des anomalies via interpolation 
    # (On demande a l'IA de lisser les trous causés par l'exubérance irrationelle)
    df_propre = df.copy()
    if 'anomalie' in df_propre.columns:
        df_propre.loc[df_propre['anomalie'] == -1, 'prix_fcfa'] = np.nan
        df_propre['prix_fcfa'] = df_propre['prix_fcfa'].interpolate(method='time')

    # ARIMA Modèle (Tendance de fond)
    modele_arima = ARIMA(df_propre['prix_fcfa'], order=(5, 1, 0)) # p,d,q
    resultats_arima = modele_arima.fit()

    # Prévision
    prevision = resultats_arima.forecast(steps=jours_a_predire)
    
    # Construction de l'index des futures dates (Business Days)
    derniere_date = df_propre.index[-1]
    dates_futures = pd.date_range(start=derniere_date + pd.Timedelta(days=1), periods=jours_a_predire, freq='D')
    df_prevision = pd.Series(prevision.values, index=dates_futures)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df_propre.index, df_propre['prix_fcfa'], label='Historique Lissée (Bruit Retiré)', color='green')
    
    ax.plot(df_prevision.index, df_prevision, 
            label=f"Prévision d'Inflation ARIMA ({jours_a_predire} jours)", 
            color='orange', linestyle='--', linewidth=3)
    
    ax.axvline(x=derniere_date, color='black', linestyle=':', label="Aujourd'hui")

    ax.set_title(f"Prévision des Tendances d'Inflation à {jours_a_predire} jours - {produit_nom}", fontsize=14, fontweight='bold')
    ax.set_xlabel('Date')
    ax.set_ylabel('Prix (FCFA)')
    ax.legend(loc="upper left")
    plt.tight_layout()
    
    return fig, df_prevision
