# -------------------------------------------------------
# Dashboard KPI – Newsletters
# Application Streamlit pour analyser des statistiques d'emailing
# -------------------------------------------------------

import streamlit as st            # Streamlit : pour créer l'application web
from pathlib import Path          # Path : pour gérer les chemins de fichiers (logo)
import pandas as pd               # Pandas : pour manipuler les données sous forme de tableau
import plotly.express as px       # Plotly : pour créer des graphiques interactifs


# -------------------------------------------------------
# 1. CONFIGURATION DE LA PAGE
# -------------------------------------------------------
# Ici, on définit les paramètres généraux de la page Streamlit :
# - le titre de l'onglet
# - la mise en page ("wide" pour utiliser toute la largeur de l'écran)
st.set_page_config(
    page_title="Dashboard KPI – Newsletters",
    layout="wide"
)


# -------------------------------------------------------
# 2. LOGO + TITRE
# -------------------------------------------------------
# On construit le chemin vers le logo à partir du fichier actuel (__file__)
# Path(__file__).parent = dossier où se trouve ce script
# On lui ajoute "assets/cic_logo_club.png"
logo_path = Path(__file__).parent / "assets" / "cic_logo_club.png"

# On teste si le fichier du logo existe réellement
if logo_path.exists():
    # Si oui, on affiche l'image avec une largeur de 200 pixels
    st.image(str(logo_path), width=200)
else:
    # Sinon, on affiche un message d’avertissement, mais ça n'empêche pas l'app de fonctionner
    st.warning("⚠️ Logo non trouvé. Vérifie le dossier 'assets' et le nom du fichier.")

# Titre principal du dashboard
st.title("📬 Dashboard KPI – Newsletters (version simplifiée)")

# Petit texte d'introduction pour expliquer le but de l'application
st.write(
    "Cette application permet de charger un fichier de statistiques "
    "de newsletters (CSV ou Excel) et de calculer quelques KPI simples."
)

# Ligne de séparation visuelle
st.markdown("---")


# -------------------------------------------------------
# 3. UPLOAD DU FICHIER
# -------------------------------------------------------
# On crée un composant Streamlit pour que l'utilisateur puisse importer un fichier
# On limite le type de fichier à .csv ou .xlsx
file = st.file_uploader(
    "Choisir un fichier (.csv ou .xlsx)",
    type=["csv", "xlsx"]
)

# Si aucun fichier n'a encore été importé :
if file is None:
    # On affiche un message d'information
    st.info(
        "➡️ Charge un fichier pour commencer "
        "(par exemple *essai_newsletters.csv*)."
    )
    # Et on arrête l'exécution du reste du script pour éviter les erreurs
    st.stop()


# -------------------------------------------------------
# 4. LECTURE DU FICHIER
# -------------------------------------------------------
# Ici, on détecte le type de fichier importé pour utiliser la bonne fonction Pandas
if file.name.lower().endswith(".csv"):
    # Si le fichier est un CSV, on le lit avec read_csv
    df = pd.read_csv(file)
else:
    # Sinon, on le lit comme un fichier Excel
    df = pd.read_excel(file)


# -------------------------------------------------------
# 5. VÉRIFICATION DES COLONNES
# -------------------------------------------------------
# On liste les colonnes indispensables pour nos calculs de KPI
required_cols = [
    "send_datetime", "campaign", "sent", "delivered",
    "unique_opens", "unique_clicks", "bounces",
    "unsubscribes", "complaints"
]

# On vérifie si certaines colonnes attendues manquent dans le fichier
missing = [col for col in required_cols if col not in df.columns]

# Si la liste "missing" n'est pas vide, c'est qu'il manque des colonnes
if missing:
    # On affiche un message d’erreur expliquant lesquelles sont absentes
    st.error(f"Colonnes manquantes dans le fichier : {missing}")
    # Et on arrête le script pour éviter de travailler sur un fichier incomplet
    st.stop()


# -------------------------------------------------------
# 6. PRÉPARATION DES DONNÉES
# -------------------------------------------------------
# a) Conversion de la date/heure d'envoi
# On convertit la colonne "send_datetime" en type "datetime"
# errors="coerce" : si une ligne est mal formée, elle sera mise à NaT (valeur manquante)
df["send_datetime"] = pd.to_datetime(df["send_datetime"], errors="coerce")

# On crée une nouvelle colonne "date" qui contient uniquement la date (sans l'heure)
df["date"] = df["send_datetime"].dt.date

# b) Conversion des colonnes numériques
# On définit la liste des colonnes qui sont censées contenir des chiffres
num_cols = [
    "sent", "delivered", "unique_opens", "unique_clicks",
    "bounces", "unsubscribes", "complaints"
]

# Pour chacune de ces colonnes :
for col in num_cols:
    # On s'assure que les valeurs sont bien des nombres
    # errors="coerce" convertit les valeurs invalides en NaN (valeur manquante)
    # fillna(0) remplace ensuite les NaN par 0
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)


# -------------------------------------------------------
# 7. CALCUL DES KPI GLOBAUX
# -------------------------------------------------------
# On définit une fonction utilitaire pour calculer un pourcentage :
# numerateur / denominateur * 100, en évitant la division par zéro
def rate(numerateur, denominateur):
    denominateur = float(denominateur)
    if denominateur <= 0:
        return 0.0
    return float(numerateur) / denominateur * 100


# On calcule les totaux globaux sur l'ensemble du fichier
tot_sent = int(df["sent"].sum())             # Total des emails envoyés
tot_del  = int(df["delivered"].sum())        # Total des emails délivrés
tot_uo   = int(df["unique_opens"].sum())     # Total des ouvertures uniques
tot_uc   = int(df["unique_clicks"].sum())    # Total des clics uniques
tot_b    = int(df["bounces"].sum())          # Total des bounces (non délivrés)
tot_un   = int(df["unsubscribes"].sum())     # Total des désabonnements
tot_cp   = int(df["complaints"].sum())       # Total des plaintes (spam)


# À partir de ces totaux, on calcule les différents taux en pourcentage
open_rate   = rate(tot_uo, tot_del)   # Taux d’ouverture = ouverts / délivrés
bounce_rate = rate(tot_b,  tot_sent)  # Taux de rebond = bounces / envoyés
unsub_rate  = rate(tot_un, tot_del)   # Taux de désabonnement = désabonnements / délivrés
compl_rate  = rate(tot_cp, tot_del)   # Taux de plainte = plaintes / délivrés


# -------------------------------------------------------
# 8. AFFICHAGE DES KPI GLOBAUX
# -------------------------------------------------------
# On affiche un sous-titre pour cette section
st.subheader("KPI globaux")

# On divise l'écran en 6 colonnes pour aligner les KPI sur une seule ligne
c1, c2, c3, c4, c5, c6 = st.columns(6)

# Chaque "metric" affiche un indicateur :
# - un label (texte)
# - une valeur (formatée)
c1.metric("📬 Envoyés", f"{tot_sent:,}".replace(",", " "))
c2.metric("📨 Délivrés", f"{tot_del:,}".replace(",", " "))
c3.metric("👁️ Open rate", f"{open_rate:.1f}%")
c4.metric("📭 Bounce rate", f"{bounce_rate:.1f}%")
c5.metric("🚫 Unsub rate", f"{unsub_rate:.1f}%")
c6.metric("⚠️ Complaint rate", f"{compl_rate:.1f}%")


# -------------------------------------------------------
# 9. VISUALISATIONS (GRAPHIQUES)
# -------------------------------------------------------
st.markdown("---")
st.subheader("📈 Visualisation des KPI")

# a) Graphique en barres : volume par indicateur
# On construit un petit DataFrame à partir des totaux
kpi_df = pd.DataFrame({
    "KPI": [
        "Envoyés",
        "Délivrés",
        "Ouvertures uniques",
        "Clics uniques",
        "Bounces",
        "Désabonnements",
        "Plaintes"
    ],
    "Valeur": [
        tot_sent,
        tot_del,
        tot_uo,
        tot_uc,
        tot_b,
        tot_un,
        tot_cp
    ]
})

# On crée un graphique en barres avec Plotly Express
fig_bar = px.bar(
    kpi_df,
    x="KPI",         # Axe horizontal : le nom du KPI
    y="Valeur",      # Axe vertical : la valeur numérique
    text="Valeur",   # Affiche la valeur au-dessus de chaque barre
    color="KPI",     # Chaque KPI a une couleur différente
    title="Volume par indicateur"
)

# On positionne le texte à l'extérieur des barres pour plus de lisibilité
fig_bar.update_traces(textposition="outside")
# On ajuste les titres des axes
fig_bar.update_layout(xaxis_title="", yaxis_title="Nombre")

# On affiche le graphique dans Streamlit
st.plotly_chart(fig_bar, use_container_width=True)


# b) Camembert : répartition des statuts des emails
pie_df = pd.DataFrame({
    "Statut": ["Délivrés", "Bounces", "Désabonnements", "Plaintes"],
    "Valeur": [tot_del, tot_b, tot_un, tot_cp]
})

# On crée un graphique en secteurs (camembert)
fig_pie = px.pie(
    pie_df,
    names="Statut",   # Chaque secteur représente un statut
    values="Valeur",  # La taille du secteur correspond à la valeur
    title="Répartition des statuts des emails"
)

# On affiche le camembert
st.plotly_chart(fig_pie, use_container_width=True)


# -------------------------------------------------------
# 10. APERÇU DES DONNÉES BRUTES
# -------------------------------------------------------
st.markdown("---")
st.subheader("Aperçu des données brutes")

# On affiche les 5 premières lignes du DataFrame
# Cela permet de vérifier visuellement que les données importées sont cohérentes
st.dataframe(df.head())
