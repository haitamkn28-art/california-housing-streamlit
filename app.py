import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pandas.plotting import scatter_matrix
from scipy.stats import shapiro

st.set_page_config(page_title="Analyse des Prix des Logements - Californie", layout="wide")


@st.cache_data
def charger_donnees():
    try:
        chemin = 'data/housing.csv'
        data = pd.read_csv(chemin)
        return data
    except:
        return None

data_brute = charger_donnees()

if data_brute is None:
    st.error("Erreur de Lecture du fichier de données")
    st.stop()

data = data_brute.copy()
data['total_bedrooms'] = data['total_bedrooms'].fillna(data['total_bedrooms'].median())

col_num = data.select_dtypes(include='number').columns.tolist()
col_cat = data.select_dtypes(exclude='number').columns.tolist()

description_var = {
    'longitude': "Longitude du logement (position géographique Ouest-Est)",
    'latitude': "Latitude du logement (position géographique Nord-Sud)",
    'housing_median_age': "Âge médian des logements du secteur (en années)",
    'total_rooms': "Nombre total de pièces dans le secteur",
    'total_bedrooms': "Nombre total de chambres dans le secteur",
    'population': "Population totale du secteur",
    'households': "Nombre total de ménages du secteur",
    'median_income': "Revenu médian des ménages du secteur (en dizaines de milliers de $)",
    'median_house_value': "Prix médian des logements du secteur (variable cible, en $)",
    'ocean_proximity': "Proximité de l'océan (catégorie)"
}

st.sidebar.title("🏠 California Housing")
st.sidebar.markdown("Projet 1 - Institut Teccart")
menu = st.sidebar.selectbox(
    "Navigation",
    ['Accueil', 'Exploration des Données', 'Statistiques Descriptives', 'Visualisation', 'Rapport et Recommandations']
)

st.sidebar.markdown("---")
st.sidebar.caption("Réalisé par Haitam Kounounou - Été 2026")

if menu == 'Accueil':
    st.markdown(
        """
        <div style='text-align:center'>
        <h1 style='color:yellow'> Analyse des Facteurs Influençant le Prix des Logements </h1>
        <p style='color:blue'> Cas du marché immobilier résidentiel en Californie </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption("Bienvenue dans l'application d'analyse du jeu de données California Housing Prices")

    st.write("""
    Cette application permet d'explorer le jeu de données **California Housing Prices**
    afin d'identifier les caractéristiques des logements ayant le plus grand impact sur
    leur prix de vente. Elle contient une exploration des données, une analyse statistique
    descriptive complète, des visualisations pertinentes et un rapport final avec des
    recommandations stratégiques pour les agences immobilières.
    """)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Nombre de logements", f"{data.shape[0]:,}")
    col2.metric("Nombre de variables", f"{data.shape[1]}")
    col3.metric("Prix médian", f"${data['median_house_value'].median():,.0f}")
    col4.metric("Revenu médian", f"{data['median_income'].median():.2f} (x10k $)")

    st.subheader("Aperçu du jeu de données")
    st.dataframe(data.head(10))

elif menu == 'Exploration des Données':
    st.header("Exploration des Données")

    st.subheader("1. Dimensions du jeu de données")
    st.write(f"Nombre de lignes : **{data.shape[0]}**")
    st.write(f"Nombre de colonnes : **{data.shape[1]}**")

    st.subheader("2. Types des variables")
    st.dataframe(data.dtypes.rename('Type').astype(str))

    st.subheader("3. Description des variables")
    desc_df = pd.DataFrame({
        'Variable': description_var.keys(),
        'Description': description_var.values()
    })
    st.table(desc_df)

    st.subheader("4. Aperçu des données")
    n = st.slider("Nombre de lignes à afficher :", 3, 20, 5)
    tab1, tab2 = st.tabs(["Premières lignes (head)", "Dernières lignes (tail)"])
    with tab1:
        st.dataframe(data.head(n))
    with tab2:
        st.dataframe(data.tail(n))

    st.subheader("5. Valeurs manquantes")
    manquantes = data_brute.isnull().sum()
    st.write(f"Total des valeurs manquantes dans les données brutes : **{data_brute.isnull().sum().sum()}**")
    st.dataframe(manquantes.rename('Valeurs manquantes'))
    if manquantes.sum() > 0:
        st.info("La colonne **total_bedrooms** contient des valeurs manquantes. "
                "Elles ont été remplacées par la **médiane** de la colonne pour la suite de l'analyse "
                "(le remplacement par la médiane est préférable à la moyenne car il est moins sensible "
                "aux valeurs extrêmes).")

    st.subheader("6. Répartition par proximité de l'océan (ocean_proximity)")
    repartition = data.groupby('ocean_proximity').size().sort_values(ascending=False)
    col1, col2 = st.columns([1, 2])
    with col1:
        st.dataframe(repartition.rename('Nombre de logements'))
    with col2:
        fig, ax = plt.subplots()
        repartition.plot(kind='bar', ax=ax, color='steelblue')
        ax.set_ylabel("Nombre de logements")
        ax.set_title("Répartition des logements selon la proximité de l'océan")
        st.pyplot(fig)

elif menu == 'Statistiques Descriptives':
    st.header("Statistiques Descriptives")

    pd.set_option('display.float_format', '{:.2f}'.format)

    st.subheader("1. Résumé statistique (describe)")
    st.dataframe(data[col_num].describe().T)

    st.subheader("2. Mesures de tendance centrale et de dispersion")
    stats_df = pd.DataFrame({
        'Moyenne': data[col_num].mean(),
        'Médiane': data[col_num].median(),
        'Variance': data[col_num].var(),
        'Écart-type': data[col_num].std(),
        'Min': data[col_num].min(),
        'Max': data[col_num].max(),
        'Étendue': data[col_num].max() - data[col_num].min()
    })
    st.dataframe(stats_df)

    st.subheader("3. Matrice de corrélation")
    methode = st.radio("Méthode de corrélation :", ['pearson', 'spearman'], horizontal=True)
    correlation = data[col_num].corr(method=methode)
    st.dataframe(correlation.round(3))

    st.subheader("4. Corrélation avec le prix médian (median_house_value)")
    corr_prix = correlation['median_house_value'].drop('median_house_value').sort_values(ascending=False)
    st.dataframe(corr_prix.rename('Corrélation avec le prix'))
    st.bar_chart(corr_prix)

    st.subheader("5. Test de normalité (Shapiro-Wilk)")
    st.write("Le test de Shapiro-Wilk vérifie si une variable suit une distribution normale "
             "(H0 : la variable suit une loi normale).")
    variable_test = st.selectbox("Choisir une variable :", col_num)
    echantillon = data[variable_test].sample(min(5000, len(data)), random_state=42)
    stat, p_value = shapiro(echantillon)
    st.write(f"Statistique = {stat:.4f}, p-value = {p_value:.4f}")
    if p_value > 0.05:
        st.success(f"La variable **{variable_test}** suit une distribution Normale (p-value > 0.05).")
    else:
        st.warning(f"La variable **{variable_test}** ne suit pas une distribution Normale (p-value ≤ 0.05).")
    st.caption("Test réalisé sur un échantillon aléatoire de 5000 observations maximum pour des raisons de performance.")

elif menu == 'Visualisation':
    st.header("Visualisation des Données")

    st.subheader("Les corrélations :")
    figure, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(data[col_num].corr(method='pearson'), annot=True, ax=ax, cmap='coolwarm', fmt='.2f')
    ax.set_title("Matrice de Corrélation")
    st.pyplot(figure)

    st.subheader("Les histogrammes :")
    fig_hist = data[col_num].hist(figsize=(14, 10), bins=25, layout=(3, 3), grid=True, color='steelblue')
    plt.tight_layout()
    st.pyplot(plt.gcf())

    st.subheader("Histogramme du prix médian des logements")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(data['median_house_value'], bins=40, color='seagreen', edgecolor='black')
    ax.set_xlabel("Prix médian ($)")
    ax.set_ylabel("Fréquence")
    ax.set_title("Distribution du prix médian des logements")
    st.pyplot(fig)

    st.subheader("Les boîtes à moustaches (boxplots) :")
    data[col_num].plot(kind='box', subplots=True, figsize=(15, 12), layout=(3, 3))
    plt.tight_layout()
    st.pyplot(plt.gcf())

    st.subheader("Boxplot du prix selon la proximité de l'océan")
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.boxplot(data=data, x='ocean_proximity', y='median_house_value', ax=ax, palette='Set2')
    ax.set_title("Prix médian selon la proximité de l'océan")
    st.pyplot(fig)

    st.subheader("Nombre de valeurs aberrantes (outliers) - Méthode IQR")
    result = []
    for c in col_num:
        Q1 = np.percentile(data[c], 25)
        Q2 = np.percentile(data[c], 50)
        Q3 = np.percentile(data[c], 75)
        x = Q3 - Q1
        borne_inf = Q1 - 1.5 * x
        borne_sup = Q3 + 1.5 * x
        outliers_inf = np.sum(data[c] < borne_inf)
        outliers_sup = np.sum(data[c] > borne_sup)
        outliers_total = outliers_inf + outliers_sup
        result.append({
            "colonne": c, "Q1": Q1, "Q2 (médiane)": Q2, "Q3": Q3,
            "Borne Inf": borne_inf, "Borne Sup": borne_sup,
            "Outliers Inf": outliers_inf, "Outliers Sup": outliers_sup,
            "Total": outliers_total
        })
    resultat_df = pd.DataFrame(result).sort_values("Total", ascending=False)
    st.dataframe(resultat_df)

    st.subheader("Carte géographique des logements (couleur = prix médian)")
    fig, ax = plt.subplots(figsize=(9, 7))
    scatter = ax.scatter(data['longitude'], data['latitude'], c=data['median_house_value'],
                          cmap='viridis', alpha=0.4, s=data['population'] / 100)
    plt.colorbar(scatter, label='Prix médian ($)')
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_title("Répartition géographique des logements en Californie (taille = population)")
    st.pyplot(fig)

    st.subheader("Nuage de points : Revenu médian vs Prix médian")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(data['median_income'], data['median_house_value'], alpha=0.2, color='darkorange')
    ax.set_xlabel("Revenu médian (x10k $)")
    ax.set_ylabel("Prix médian ($)")
    ax.set_title("Relation entre le revenu médian et le prix médian des logements")
    st.pyplot(fig)

    st.subheader("Matrice de nuages de points (scatter_matrix)")
    st.caption("Calculé sur un échantillon de 1000 logements pour des raisons de performance.")
    echantillon = data.sample(1000, random_state=42)
    variables_scatter = st.multiselect(
        "Choisir les variables à comparer :",
        col_num,
        default=['median_income', 'housing_median_age', 'total_rooms', 'median_house_value']
    )
    if len(variables_scatter) >= 2:
        fig = scatter_matrix(echantillon[variables_scatter], figsize=(12, 12), c='g', alpha=0.5)
        plt.tight_layout()
        st.pyplot(plt.gcf())
    else:
        st.warning("Veuillez sélectionner au moins deux variables.")

    st.subheader("Pairplot selon la proximité de l'océan")
    st.caption("Calculé sur un échantillon de 500 logements pour des raisons de performance.")
    echantillon2 = data.sample(500, random_state=42)
    fig = sns.pairplot(echantillon2, hue='ocean_proximity',
                        vars=['median_income', 'housing_median_age', 'median_house_value'])
    st.pyplot(fig)

elif menu == 'Rapport et Recommandations':
    st.markdown("<h1 style='color:yellow'>Rapport Final</h1>", unsafe_allow_html=True)

    correlation = data[col_num].corr(method='pearson')
    corr_prix = correlation['median_house_value'].drop('median_house_value').sort_values(ascending=False, key=abs)
    top_facteur = corr_prix.index[0]
    top_valeur = correlation['median_house_value'][top_facteur]

    prix_moyen_par_zone = data.groupby('ocean_proximity')['median_house_value'].mean().sort_values(ascending=False)
    zone_plus_chere = prix_moyen_par_zone.index[0]
    zone_moins_chere = prix_moyen_par_zone.index[-1]

    st.subheader("1. Synthèse de l'analyse")
    st.write(f"""
    L'analyse porte sur **{data.shape[0]:,} logements** répartis à travers la Californie.
    Le prix médian des logements varie de **${data['median_house_value'].min():,.0f}** à
    **${data['median_house_value'].max():,.0f}**, avec un prix médian global de
    **${data['median_house_value'].median():,.0f}** et un écart-type de
    **${data['median_house_value'].std():,.0f}**, ce qui traduit une forte dispersion des prix
    selon les secteurs.
    """)

    st.subheader("2. Facteurs les plus influents sur le prix")
    st.dataframe(corr_prix.rename('Corrélation avec le prix (Pearson)'))
    st.write(f"""
    Le facteur ayant la plus forte corrélation avec le prix médian des logements est
    **{top_facteur}** (corrélation = {top_valeur:.2f}). Cela signifie que le revenu médian
    des ménages d'un secteur est de loin le meilleur indicateur du prix des logements dans
    ce secteur : plus le revenu médian est élevé, plus les prix ont tendance à augmenter.

    Les autres caractéristiques structurelles (nombre de pièces, nombre de chambres, âge du
    logement) ont un impact beaucoup plus faible sur le prix pris individuellement, tandis que
    la position géographique (latitude/longitude) montre que les logements situés au sud et
    proches de la côte tendent à être plus chers.
    """)

    st.subheader("3. Impact de la localisation géographique")
    st.dataframe(prix_moyen_par_zone.rename('Prix moyen ($)').apply(lambda v: f"${v:,.0f}"))
    st.write(f"""
    Les logements classés **{zone_plus_chere}** affichent le prix moyen le plus élevé, tandis
    que les logements **{zone_moins_chere}** affichent le prix moyen le plus bas. La proximité
    de l'océan constitue donc un facteur de valorisation important, indépendamment des
    caractéristiques physiques du logement.
    """)

    st.subheader("4. Recommandations stratégiques pour les agences immobilières")
    st.markdown(f"""
    - **Prioriser le revenu médian du secteur** comme critère d'estimation rapide du prix
      d'un bien, car c'est le facteur le plus déterminant identifié dans cette analyse.
    - **Valoriser la proximité de l'océan** dans les argumentaires de vente et le marketing :
      les zones **{zone_plus_chere}** justifient une prime de prix par rapport aux zones
      **{zone_moins_chere}**.
    - **Segmenter les stratégies commerciales par région géographique** plutôt que d'appliquer
      un modèle de prix unique à l'échelle de l'État, étant donné la forte dispersion des prix
      observée selon la localisation (latitude/longitude).
    - **Surveiller les secteurs à forte densité de population** (population et households
      élevés) qui peuvent indiquer une pression immobilière et des opportunités de négociation.
    - **Traiter les valeurs aberrantes avec prudence** lors de l'estimation automatique des
      prix (voir la table des outliers dans la section Visualisation), car plusieurs variables
      présentent une proportion significative de valeurs extrêmes qui peuvent fausser les
      moyennes utilisées dans les modèles de tarification.
    - **Anticiper la saturation du marché** dans les secteurs où l'âge médian des logements
      est élevé, en orientant les clients vers des biens à rénover ou en ajustant les prix
      en fonction de l'état général estimé du parc immobilier.
    """)

    st.subheader("5. Conclusion")
    st.write("""
    Le revenu médian des ménages et la localisation géographique (notamment la proximité de
    l'océan) constituent les deux leviers principaux expliquant la formation des prix sur le
    marché résidentiel californien. Une entreprise immobilière gagnerait à orienter ses
    stratégies de tarification et de prospection en priorité autour de ces deux dimensions,
    tout en tenant compte des spécificités locales de chaque secteur.
    """)