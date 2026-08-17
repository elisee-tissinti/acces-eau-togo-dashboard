# 💧 Accès à l'Eau Potable au Togo — Dashboard Décisionnel

Version optimisée (design system institutionnel) du dashboard réalisé dans le cadre de la **Togo AI Lab Data Competition**. L'application reste construite avec **Streamlit**, **Plotly** et **Folium** ; seule la couche de présentation a été retravaillée — toutes les données, calculs, filtres et modèle de scoring d'origine sont conservés à l'identique.

---

## 📁 Structure du projet

```
/dashboard
  ├── app.py                       # Application Streamlit (5 vues)
  ├── requirements.txt             # Dépendances Python
  ├── README.md
  └── /data
      ├── points_eau_clean.csv     # 285 ouvrages (COSO + TdE)
      ├── points_eau_clean.geojson
      └── cantons_togo.geojson     # 388 cantons, indice FRI
```

## 🚀 Lancement

```bash
pip install -r requirements.txt
streamlit run app.py
```
L'application s'ouvre sur `http://localhost:8501`.

## 🎨 Ce qui a changé dans cette version

- **Design system** : palette institutionnelle Deep Teal / Aqua (`#0F4C5C`, `#0EA5A8`), rouge/orange/vert réservés respectivement au critique, à la vigilance et au favorable.
- **Header premium** en zone blanche (plus de bandeau coloré plein écran) avec badges de contexte.
- **Sidebar** réorganisée par sections (périmètre géographique, type d'ouvrage, source) avec chips bleu-turquoise (jamais rouges) et périmètre "Toutes régions" par défaut.
- **Navigation** renommée en 5 étapes numérotées (01 → 05), orientées question plutôt que jargon technique.
- **Page Priorisation** repensée comme pièce maîtresse : podium des 3 priorités, mini-cards de pondération, explication région par région ("pourquoi cette région est prioritaire"), matrice décisionnelle 2D à quadrants, tableau final avec heatmap douce sur le score.
- **Distinction explicite** Donnée source / Proxy / Indicateur calculé / Recommandation, via un lexique dépliable et des badges inline.
- **Pression démographique** : les régions sans ouvrage livré recensé (Maritime, Plateaux) affichent désormais "Non calculable" au lieu d'un ratio trompeur, avec explication.
- **Graphiques Plotly harmonisés** : fond transparent, grilles légères, palettes cohérentes (plus de rainbow / Viridis), pas de 3D.
- **Bloc "Qualité des données"** dépliable sur la vue Carte (exploitables, non géolocalisés, non renseignés, non évaluables).

Aucune donnée n'a été inventée, aucun proxy n'a été présenté comme mesure directe, et tous les avertissements méthodologiques d'origine sont conservés (repris dans des encarts dépliables "Note méthodologique").

---

## 📊 Les 5 vues

1. **01 — Carte & parc** : cartographie Folium/Plotly des 285 ouvrages, KPI de synthèse, bloc qualité des données.
2. **02 — État des infrastructures** : taux de réhabilitation par région, structure du parc, tableau détaillé.
3. **03 — Pression démographique** : ratio population / ouvrages livrés, avec gestion explicite des régions non calculables.
4. **04 — Risque d'inondation** : hero KPI (ouvrages exposés), diagnostic territorial du risque (FRI > 75ᵉ percentile).
5. **05 — Priorisation** : score pondéré (réhabilitation / pression / inondation), podium, matrice décisionnelle, tableau final actionnable.

## 🛡️ Note de transparence sur les données

- **Statut COSO** : avancement administratif du chantier, utilisé comme proxy de livraison — pas une mesure de panne en temps réel.
- **Données TdE** : aucune variable d'état opérationnel dans le fichier source ; les 67 ouvrages concernés sont étiquetés *"Non renseigné (TdE)"*.
- **Géolocalisation** : 153 ouvrages en GPS d'origine, 115 imputés par centroïde de canton, 17 ouvrages COSO non cartographiés (visibles dans les tableaux uniquement).
- **Risque d'inondation (FRI)** : jointure spatiale point-in-polygon ouvrage/canton, repli sur le canton le plus proche (< 5 km) en cas d'échec ; 18 ouvrages (6,3%) restent sans FRI déterminé et sont affichés comme tels.
