# 💧 Accès à l’eau potable au Togo — Dashboard décisionnel

## Présentation

Dashboard décisionnel consacré à l’analyse de l’accès à l’eau potable au Togo. L’application mobilise des données publiques relatives aux infrastructures hydrauliques, à la population et au risque d’inondation afin de produire un diagnostic territorial et d’appuyer la priorisation des interventions.

## Objectifs

- Cartographier les infrastructures hydrauliques disponibles ;
- analyser l’état du parc et les besoins de réhabilitation ;
- mettre en regard la population et les ouvrages recensés ;
- croiser les infrastructures avec le risque d’inondation ;
- proposer une priorisation territoriale des interventions.

## Sources de données

- **Projet COSO** — infrastructures hydrauliques et état d’avancement des microprojets ;
- **TdE** — châteaux d’eau et forages ;
- **Population** — données par subdivision administrative ;
- **Flood Risk Index (FRI)** — données de risque d’inondation à l’échelle cantonale.

## Méthodologie

Le traitement repose sur les étapes suivantes :

**nettoyage des données → harmonisation géographique → géolocalisation → agrégation territoriale → normalisation → scoring pondéré → priorisation.**

Le score de priorité combine trois dimensions :

- Réhabilitation : **45 %**
- Pression démographique : **35 %**
- Risque d’inondation : **20 %**

Les pondérations sont ajustables dans le dashboard afin d’examiner leur influence sur la hiérarchisation des territoires.

## Transparence et limites

- Les statuts COSO renseignent l’avancement administratif des projets et ne constituent pas une mesure directe de fonctionnalité des ouvrages.
- Les informations d’état non disponibles dans les données TdE sont conservées comme **non renseignées**.
- Certaines coordonnées ont été complétées par une localisation de référence lorsque les coordonnées GPS d’origine n’étaient pas disponibles.
- Certains ouvrages ne disposent pas d’un appariement direct avec le FRI et sont signalés comme non déterminés.
- Le score de priorité constitue un outil d’aide à la décision fondé sur les données disponibles.

## Structure du projet

```text
/dashboard
├── app.py
├── requirements.txt
├── README.md
└── data/
    ├── points_eau_clean.csv
    ├── points_eau_clean.geojson
    └── cantons_togo.geojson
```

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Réalisé par

**Elisée Tissinti**

Projet réalisé dans le cadre de la **Togo AI Lab Data Competition — Environnement | Défi 01**.
