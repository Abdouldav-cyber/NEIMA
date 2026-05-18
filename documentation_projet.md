# Documentation Technique : SOC Analyse Inflation Burkina Faso

Ce document décrit en détail la logique d'implémentation complète (de A à Z) du projet de détection et d'analyse de l'inflation des produits de première nécessité au Burkina Faso.

---

## 1. Architecture et Technologies Utilisées

Le projet est conçu de manière modulaire, séparant la collecte de données, le stockage, l'intelligence artificielle et l'interface utilisateur.

* **Langage Principal** : Python 3.9+
* **Frontend / Dashboard** : Streamlit (Création d'interfaces web interactives)
* **Base de Données (Data Warehouse)** : SQLite3 (Léger, intégré et parfait pour l'historisation)
* **Manipulation de Données** : Pandas & Numpy
* **Machine Learning** : Scikit-Learn (Isolation Forest) & Statsmodels (ARIMA)
* **Web Scraping** : Requests & BeautifulSoup4

---

## 2. Logique d'Implémentation de A à Z

### Étape A : L'Extraction des Données (Le Scraper - `scraper.py`)
La première étape consiste à récupérer les prix en temps réel.
* **Logique :** Un robot (la classe `EnhancedBurkinaScraper`) se connecte aux sites e-commerce locaux (ex: Ubuy, Faso-Ecommerce). Il simule le comportement d'un navigateur humain (Rotation de `User-Agent`) pour éviter d'être bloqué.
* **Mode Démo (Mock) :** Pour la soutenance, si le site cible est hors ligne, le paramètre `mock=True` génère un prix mathématiquement réaliste autour du prix du marché. Il capte l'horodatage exact (`datetime.now()`) pour une traçabilité à la seconde près.

### Étape B : L'Entrepôt de Données (Le Data Warehouse - `database.py`)
Toutes les données extraites doivent être stockées pour permettre à l'IA d'apprendre.
* **Logique :** Utilisation d'une base locale `inflation_bf_warehouse.db`.
* **Génération de l'Historique :** Lors du premier lancement, la fonction `generate_historical_data` crée artificiellement **500 jours d'historique** dans le passé. Elle applique une formule mathématique : `Prix de Base + Tendance Inflationniste Linéaire + Bruit (Volatilité) + Pics de Spéculation Aléatoires`. Cela permet de fournir suffisamment de matière à l'IA pour démarrer immédiatement.

### Étape C : L'Écoute Réseau (Le Daemon - `app.py`)
Pour simuler un "Centre Opérationnel de Sécurité" (SOC) qui surveille l'inflation H24.
* **Logique :** Au démarrage de l'application (`app.py`), un **Thread d'arrière-plan** (Tâche asynchrone) est lancé via la librairie `threading`. Ce robot tourne en boucle infinie (caché de l'utilisateur) et exécute le Scraper toutes les **10 secondes**. Il insère chaque nouveau prix détecté directement dans la base SQLite.

### Étape D : L'Intelligence Artificielle (`machine_learning.py`)
Deux algorithmes sont implémentés pour analyser le marché :
1. **Isolation Forest (Détection d'Anomalies) :** C'est un modèle d'Apprentissage Non Supervisé. Il trace des "arbres" pour isoler les données. Les prix normaux nécessitent de nombreuses coupures pour être isolés, tandis qu'un pic de spéculation brutal (anomalie) est isolé très vite. Le modèle attribue la valeur `-1` à ces anomalies.
2. **ARIMA (Prévision de Séries Temporelles) :** (AutoRegressive Integrated Moving Average). Avant de prédire l'avenir, le code "lisse" les anomalies trouvées par l'Isolation Forest (interpolation linéaire) pour ne garder que la tendance de fond. Ensuite, ARIMA étudie la pente des 500 derniers jours pour projeter le prix sur les mois à venir.

---

## 3. Comment Fonctionne le Dashboard (Guide de Navigation)

L'interface web (gérée par Streamlit dans `app.py`) est conçue en "Dark Mode" premium (configuré dans `.streamlit/config.toml`).

### Le Menu Latéral (Sidebar)
* Il affiche le drapeau du Burkina Faso et le contexte du projet.
* Un **Sélecteur de Denrée** permet de filtrer toute l'analyse (Riz, Sucre, Huile, Farine, Lait, Maïs). Dès qu'un produit est sélectionné, l'historique et les calculs de l'IA se mettent à jour instantanément pour ce produit.
* Un **Bouton d'Administration (Réinitialisation)** permet de purger la base et de recréer l'historique (utile pour réinitialiser la démo devant un jury).

### Page 1 : Vue d'ensemble (Entrepôt)
* **Objectif :** Résumer l'état actuel du marché.
* **Fonctionnement :** Affiche trois "Cartes Métriques" (KPIs) : Le prix exact d'aujourd'hui, le nombre total de données analysées, et l'évolution en pourcentage par rapport à il y a 15 jours. Affiche également le tableau de données brutes et la courbe globale du prix.

### Page 2 : Web Scraping Temps Réel
* **Objectif :** Prouver que l'application est "vivante" et surveille le web en ce moment même.
* **Fonctionnement :** Affiche la toute dernière donnée interceptée par le "Daemon" (le robot en arrière-plan). La page contient un bouton "Rafraîchir maintenant" : si l'utilisateur clique, il verra une nouvelle ligne s'ajouter au tableau, prouvant que de nouvelles données arrivent toutes les 10 secondes.

### Page 3 : IA : Détection Anomalies
* **Objectif :** Alerter sur les crises et la spéculation illégale.
* **Fonctionnement :** Exécute le modèle `Isolation Forest`. Affiche un message d'alerte rouge indiquant le nombre de jours où des anomalies ont été détectées. Sur le graphique, ces anomalies apparaissent sous forme de **gros points rouges**, permettant de visualiser très clairement les chocs exogènes (ex: fermeture de frontières, pénurie artificielle).

### Page 4 : IA : Prédiction ARIMA
* **Objectif :** Outil de gouvernance pour anticiper l'inflation.
* **Fonctionnement :** Un *Slider* permet à l'utilisateur de choisir son horizon temporel (de 7 à 90 jours dans le futur). Le modèle `ARIMA` s'entraîne en direct sur les données lissées et dessine une courbe en pointillé orange projetant le prix dans le futur. L'application calcule mathématiquement la différence de prix estimée et affiche un message ("Avertissement : +X FCFA" ou "Stabilité").
