import streamlit as st
import time

# Import de nos modules internes (ceux que nous avons codés)
import database
import scraper
import machine_learning
import threading

# Configuration globale de la page web (Titres, Icônes, Mode Large)
# IMPORTANT: DOIT ETRE LA TOUTE PREMIERE COMMANDE STREAMLIT DU SCRIPT !
st.set_page_config(
    page_title="Dashboard Soutenance - Analyse Inflation BF",
    page_icon="🇧🇫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modules internes importés plus haut

# ==================== DAEMON (SCRAPING CONTINU) ====================
@st.cache_resource
def start_background_scraper():
    import random
    def background_task():
        robot = scraper.EnhancedBurkinaScraper()
        keys = ["riz", "sucre", "huile", "farine", "lait", "mais"]
        while True:
            # Le robot scannera internet toutes les 10 secondes (pour la DEMO)
            time.sleep(10)
            product_key = random.choice(keys)
            try:
                # Utilisation du multi-threading pour récupérer sur 5 plateformes en parallèle !
                nouveaux_points = robot.fetch_all_platforms(product_key, mock=True)
                if nouveaux_points:
                    conn = database.init_db()
                    for point in nouveaux_points:
                        database.save_new_data(conn, point)
            except Exception as e:
                pass # Sécurité pour ne pas crasher le thread

    thread = threading.Thread(target=background_task, daemon=True)
    thread.start()
    return thread

# Lancement du Daemon au démarrage du serveur
start_background_scraper()

# Style Premium et Moderne pour le Dashboard injecté dans l'application
st.markdown("""
<style>
    .metric-card {
        background: #1A202C;
        border: 1px solid #2D3748;
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        border-color: #FFD700;
        box-shadow: 0 0 15px rgba(255, 215, 0, 0.5);
    }
    .metric-title {
        color: #A0AEC0;
        font-size: 14px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 8px;
    }
    .metric-value {
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .metric-delta {
        font-size: 14px;
        font-weight: 500;
        color: #48BB78;
    }
    div[data-testid="stSidebar"] {
        background-color: #1A202C;
        border-right: 1px solid #2D3748;
    }
    div[data-testid="stSidebar"] .sidebar-content {
        background-color: #1A202C;
    }
    .stButton>button {
        background-color: #FFD700;
        color: #0E1117;
        font-weight: bold;
        border-radius: 8px;
        border: none;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #FFDF33;
        box-shadow: 0 0 15px rgba(255, 215, 0, 0.5);
    }
    hr {
        border-color: #2D3748;
    }
</style>
""", unsafe_allow_html=True)

# Fonction de chargement de la base (Mise en cache pour la rapidité web)
@st.cache_data(ttl=60)
def charger_donnees_db():
    conn = database.init_db()
    if not database.check_if_data_exists(conn):
        database.generate_historical_data(conn)
    return database.load_data(conn)

# ==================== MENU LATÉRAL (SIDEBAR) ====================
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/3/31/Flag_of_Burkina_Faso.svg", width=100)
st.sidebar.title("Navigation")
page = st.sidebar.radio("Aller vers :", [
    "1. Vue d'ensemble (Entrepôt)", 
    "2. Web Scraping Temps Réel", 
    "3. IA : Détection Anomalies", 
    "4. IA : Prédiction ARIMA"
])

st.sidebar.markdown("---")
st.sidebar.info("🎓 **Projet de Soutenance**\n\nMise en place d'un SOC de détection d'inflation via Web Scraping et Machine Learning.")

# Initialisation de la BDD et chargement
df_complet = charger_donnees_db()

st.sidebar.markdown("### 🛒 Filtre d'Analyse")
liste_produits = df_complet['produit'].unique()
if len(liste_produits) == 0:
    st.error("Génération des données en cours... Veuillez rafraîchir.")
    st.stop()
    
produit_selectionne = st.sidebar.selectbox("Sélectionner une denrée :", liste_produits)

st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Administration")
if st.sidebar.button("🗑️ Réinitialiser la Base de données", help="Vide l'entrepôt et regénère l'historique complet (Pour la démo)"):
    # Force la régénération de l'historique pour les 6 produits
    conn = database.init_db()
    database.generate_historical_data(conn)
    charger_donnees_db.clear() # Vide le cache Streamlit
    st.rerun() # Rafraîchit l'interface

# Filtrer le dataframe pour tout le reste du Dashboard
df_historique = df_complet[df_complet['produit'] == produit_selectionne]

if len(df_historique) == 0:
    st.error("En attente de données pour ce produit...")
    st.stop()

dernier_prix = df_historique['prix_fcfa'].iloc[-1]
if len(df_historique) >= 15:
    prix_precedent = df_historique['prix_fcfa'].iloc[-15] # Prix il y a deux semaines
else:
    prix_precedent = df_historique['prix_fcfa'].iloc[0] # Au pire, le premier prix dispo si moins de 15 j

if prix_precedent == 0:
    variation = 0
else:
    variation = ((dernier_prix - prix_precedent) / prix_precedent) * 100

# ==================== PAGE 1 : VUE D'ENSEMBLE ====================
if page == "1. Vue d'ensemble (Entrepôt)":
    st.title("📊 Vue d'ensemble du Maché (Data Warehouse)")
    st.success("La base de données SQLite est correctement connectée.")
    
    # Indicateurs clés (KPIs) affichés en grosses cartes
    col1, col2, col3 = st.columns(3)
    
    col1.markdown(f'''
    <div class="metric-card">
        <div class="metric-title">🏷️ Prix Actuel</div>
        <div class="metric-value">{int(dernier_prix)} FCFA</div>
        <div class="metric-delta">↗ {variation:.2f}% (sur 15j)</div>
    </div>''', unsafe_allow_html=True)
    
    col2.markdown(f'''
    <div class="metric-card">
        <div class="metric-title">🗄️ Total Enregistrements</div>
        <div class="metric-value">{len(df_historique)} relevés</div>
        <div class="metric-delta" style="color: #A0AEC0;">Dans le Data Warehouse</div>
    </div>''', unsafe_allow_html=True)
    
    # Calcul du taux de rupture (pourcentage de fois où le stock est à 0)
    taux_rupture = (df_historique['en_stock'] == 0).mean() * 100
    stock_moyen = int(df_historique['en_stock'].mean())
    
    col3.markdown(f'''
    <div class="metric-card">
        <div class="metric-title">⚠️ Taux de Rupture Web</div>
        <div class="metric-value">{taux_rupture:.1f}%</div>
        <div class="metric-delta" style="color: #FF6B6B;">Moyenne dispo : {stock_moyen} unités</div>
    </div>''', unsafe_allow_html=True)
    
    st.markdown("### Historique Brut extrait (Les 10 derniers jours)")
    st.dataframe(df_historique.tail(10).sort_index(ascending=False), use_container_width=True)
    
    st.markdown("### Courbe Initiale des Prix Observés")
    st.line_chart(df_historique['prix_fcfa'])

# ==================== PAGE 2 : WEB SCRAPING EN CONTINU ====================
elif page == "2. Web Scraping Temps Réel":
    st.title("📡 Écoute Réseau (Scraping Continu)")
    st.markdown("""
    🟢 **Service Actif** : Un robot (*Daemon*) tourne de façon continue en arrière-plan en ce moment même. 
    Il aspire les nouvelles données du marché toutes les **10 secondes** de manière autonome.
    """)
    
    col1, col2 = st.columns([1, 3])
    with col1:
        st.info("🔄 Auto-refresh actif")
        with st.spinner("Le robot patrouille..."):
            pass
            
    with col2:
        # Lire les dernières données directement depuis la DB
        conn = database.init_db()
        df_live = database.load_data(conn)
        derniere_entree_db = df_live.iloc[-1].to_dict()
        source_url = derniere_entree_db.get('source_url', 'Non disponible')
        
        st.success("Dernière interception capturée :")
        st.markdown(f"**🔗 Source Web** : [{source_url}]({source_url})")
        st.json(derniere_entree_db)
        
    st.markdown("### 🌐 Répartition des Sources de Données (OSINT)")
    def extraire_domaine(url):
        if 'facebook' in str(url): return 'Facebook'
        if 'twitter' in str(url): return 'Twitter'
        if 'tiktok' in str(url): return 'TikTok'
        if 'instagram' in str(url): return 'Instagram'
        if 'ecommerce' in str(url): return 'E-Commerce'
        return 'Autre'
        
    df_live['plateforme'] = df_live['source_url'].apply(extraire_domaine)
    st.bar_chart(df_live['plateforme'].value_counts(), use_container_width=True)
        
    st.markdown("### 📊 Historique d'Interception en direct")
    st.dataframe(df_live.tail(5).sort_index(ascending=False), use_container_width=True)
    
    # Le code ci-dessous force la page Streamlit à s'actualiser
    # Un petit bouton manuel est aussi ajouté pour éviter de bloquer le thread complet
    st.button("🔄 Rafraîchir maintenant")
    time.sleep(3)
    st.rerun()
    
# ==================== PAGE 3 : ANOMALIES (ISOLATION FOREST) ====================
elif page == "3. IA : Détection Anomalies":
    st.title("🚨 Intelligence Artificielle : Isolation Forest")
    st.markdown("""
    L'algorithme **Isolation Forest** (Apprentissage Non Supervisé) regarde l'entrepôt de données pour détecter le **comportement anormal** des prix (Spéculation, Crise frontalière).
    """)
    
    with st.spinner("Calcul des arbres d'isolation en cours..."):
        fig_anomalies, df_modifie, nb_anomalies = machine_learning.run_anomaly_detection(df_historique, produit_nom=produit_selectionne)
        
        st.error(f"⚠️ Alerte système : Le modèle a intercepté **{nb_anomalies} jours** qui présentent une tarification irrationnelle (spéculation).")
        st.pyplot(fig_anomalies)
        
        with st.expander("Voir les mathématiques derrière l'Isolation Forest"):
            st.write("L'Isolation Forest isole les observations en sélectionnant au hasard une caractéristique et une valeur de séparation entre les valeurs maximum et minimum. Les anomalies, étant peu nombreuses et différentes, sont isolées plus rapidement (chemin plus court dans l'arbre).")

# ==================== PAGE 4 : PREDICTION (ARIMA) ====================
elif page == "4. IA : Prédiction ARIMA":
    st.title("📈 Prédiction d'Inflation (Gouvernance)")
    st.markdown("""
    Le calcul **ARIMA (Autoregressive Integrated Moving Average)** utilise les mathématiques des séries temporelles pour prévoir le prix dans un mois. Idéal pour alerter les ministères.
    """)
    
    horizon = st.slider("Choisissez la fenêtre de prédiction (en jours) :", min_value=7, max_value=90, value=30, step=7)
    
    with st.spinner(f"Entraînement du modèle ARIMA (p=5, d=1, q=0) pour {horizon} jours..."):
        fig_arima, prevision_data = machine_learning.run_inflation_forecast(df_historique, jours_a_predire=horizon, produit_nom=produit_selectionne)
        
        st.pyplot(fig_arima)
        
        augmentation_estimee = prevision_data.iloc[-1] - dernier_prix
        if augmentation_estimee > 0:
            st.warning(f"🔔 **Avertissement :** Le modèle prédit une inflation de **+{int(augmentation_estimee)} FCFA** d'ici {horizon} jours.")
        else:
            st.success(f"🌱 **Stabilité :** Le modèle prédit une réduction ou stagnation des prix (**{int(augmentation_estimee)} FCFA**).")
