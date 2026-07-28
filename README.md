# Analyse des Facteurs Influençant le Prix des Logements en Californie

**420-1AA-TT - Été 2026 - Institut Teccart**
Projet 1 : Application Streamlit d'analyse du jeu de données *California Housing Prices*

## Description

Cette application Streamlit permet d'explorer le jeu de données **California Housing
Prices** afin d'identifier les caractéristiques ayant le plus fort impact sur le prix des
logements résidentiels en Californie. Elle propose :

- Une exploration complète des données (dimensions, types, valeurs manquantes)
- Une analyse statistique descriptive (moyenne, médiane, variance, écart-type, corrélations)
- Des visualisations pertinentes (histogrammes, boxplots, heatmap de corrélation, carte
  géographique, scatter matrix, pairplot)
- Un rapport final avec des recommandations stratégiques pour les agences immobilières

## Structure du projet

```
.
├── app.py                 # Application Streamlit principale
├── data/
│   └── housing.csv        # Jeu de données California Housing Prices
├── requirements.txt        # Dépendances Python
└── README.md
```

## Installation et exécution

1. Cloner le dépôt :
```bash
git clone <lien-du-depot-github>
cd <nom-du-dossier>
```

2. Installer les dépendances :
```bash
pip install -r requirements.txt
```

3. Lancer l'application :
```bash
streamlit run app.py
```

## Description des données

| Variable | Description |
|---|---|
| longitude | Longitude du logement |
| latitude | Latitude du logement |
| housing_median_age | Âge médian des logements du secteur |
| total_rooms | Nombre total de pièces dans le secteur |
| total_bedrooms | Nombre total de chambres dans le secteur |
| population | Population totale du secteur |
| households | Nombre total de ménages du secteur |
| median_income | Revenu médian des ménages du secteur (x10 000 $) |
| median_house_value | Prix médian des logements du secteur (variable cible) |
| ocean_proximity | Proximité de l'océan (catégorie) |

## Auteur

Étudiant(e) - Institut Teccart, Été 2026
Cours donné par Benfriha Hichem
