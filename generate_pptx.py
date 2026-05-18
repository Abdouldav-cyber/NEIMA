import collections
import collections.abc
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

def create_presentation():
    prs = Presentation()

    # 1. Page de Garde
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "Conception et Implémentation d'un SOC pour l'Analyse de l'Inflation au Burkina Faso"
    subtitle.text = "Soutenance de fin de cycle\n\nÉtudiante : MARANGA Neimatou\nFilière : Génie Logiciel\nSpécialité : Analyse de Données\nUniversité Virtuelle du Burkina Faso | 2022-2025"

    slides_content = [
        ("Plan de la Présentation", ["Contexte et Problématique", "Objectifs du Projet", "Méthodologie et Outils", "Architecture du Système", "Collecte de Données (Scraping)", "Intelligence Artificielle (Détection & Prédiction)", "Présentation du Dashboard", "Limites et Perspectives", "Conclusion"]),
        ("Contexte", ["Le Burkina Faso fait face à une volatilité des prix des produits de première nécessité (Riz, Huile, Sucre).", "Les décideurs manquent d'outils en temps réel pour suivre la flambée des prix.", "L'émergence du e-commerce offre une opportunité de capter ces signaux instantanément."]),
        ("Problématique", ["Comment exploiter les données issues du web de manière automatisée pour détecter la spéculation et prédire l'inflation des denrées alimentaires de base au Burkina Faso ?", "Défis techniques : Récupérer des données disparates, traiter en temps réel, identifier l'inflation normale vs spéculation."]),
        ("Objectifs du Projet", ["Objectif Principal : Créer un SOC (Security Operations Center) dédié à l'analyse économique.", "Développer un robot d'extraction de données autonome.", "Construire un Data Warehouse pour historiser les prix.", "Intégrer des algorithmes de Machine Learning (Isolation Forest, ARIMA).", "Fournir un tableau de bord interactif d'aide à la décision."]),
        ("Choix Technologiques", ["Langage de Programmation : Python", "Extraction : Requests et BeautifulSoup4", "Stockage : SQLite3", "Machine Learning : Scikit-Learn et Statsmodels", "Interface Graphique : Streamlit (Thème sombre)"]),
        ("Architecture du Système (SOC)", ["1. Source : Sites E-commerce (Ubuy, Faso-Ecommerce)", "2. Collecteur : Robot Scraper (Daemon en arrière-plan)", "3. Stockage : Base de données SQLite (Historique et Temps réel)", "4. Moteur d'Analyse : Scripts Machine Learning", "5. Restitution : Dashboard Streamlit"]),
        ("Collecte des Données (Web Scraping)", ["Approche : Création d'un Daemon (tâche de fond) indépendant de l'interface.", "Résilience : Rotation des User-Agents et gestion des erreurs de connexion (Timeouts).", "Horodatage : Captation des prix à la seconde près (ISO 8601) pour un suivi ultra-précis."]),
        ("Le Data Warehouse", ["Modélisation : Table centralisée contenant l'ID, la Date exacte, le Produit, le Prix (FCFA), l'état du stock.", "Génération de l'Historique : Simulation robuste de 500 jours passés pour amorcer l'IA.", "Tendance mathématique et bruits de marché réalistes."]),
        ("IA - Détection des Anomalies (Isolation Forest)", ["Le Besoin : Repérer les pics spéculatifs anormaux.", "Algorithme : Isolation Forest (Apprentissage Non Supervisé).", "Fonctionnement : Isole les points atypiques en créant des arbres de décision aléatoires.", "Les anomalies sont isolées beaucoup plus vite que les prix normaux."]),
        ("IA - Prédiction (ARIMA)", ["Le Besoin : Anticiper le prix d'une denrée dans 30 à 90 jours.", "Algorithme : ARIMA (Autoregressive Integrated Moving Average).", "1. Lissage des anomalies (retrait du bruit).", "2. Analyse de la tendance de fond.", "3. Projection de la courbe de prix dans le futur."]),
        ("Présentation du Dashboard", ["Page 1 : Vue d'ensemble -> KPIs en temps réel, taux de rupture.", "Page 2 : Scraping Continu -> Preuve du fonctionnement en direct.", "Page 3 : Détection d'Anomalies -> Visualisation des alertes de spéculation.", "Page 4 : Prédiction ARIMA -> Tendances futures."]),
        ("Synthèse des Résultats", ["Automatisation réussie de la collecte de données sur le marché burkinabè.", "Identification efficace des comportements de tarification irrationnelle via l'IA.", "Interface web intuitive, fluide et temps-réel."]),
        ("Limites", ["Dépendance à la structure HTML des sites e-commerce.", "Le Web Scraping est vulnérable aux mises à jour des sites.", "Les prix en ligne peuvent différer légèrement des prix sur les marchés physiques (Yaar)."]),
        ("Perspectives d'Évolution", ["Intégration d'API Officielles (INSD).", "Analyse de Sentiment (NLP) sur les réseaux sociaux pour lier l'inflation aux rumeurs.", "Déploiement Cloud (AWS, Docker) et PostgreSQL."]),
        ("Conclusion & Remerciements", ["La donnée est le nouvel or. L'Analyse de Données apporte des solutions concrètes aux défis du Burkina Faso.", "Remerciements à l'Université Virtuelle du Burkina Faso et au corps professoral.", "Avez-vous des questions ?"])
    ]

    for title_text, points in slides_content:
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        title = slide.shapes.title
        body = slide.placeholders[1]
        
        title.text = title_text
        tf = body.text_frame
        
        for i, point in enumerate(points):
            if i == 0:
                tf.text = point
            else:
                p = tf.add_paragraph()
                p.text = point
                p.level = 0

    prs.save('Presentation_Soutenance_MARANGA_NEIMA.pptx')

create_presentation()
