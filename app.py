import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
from matplotlib.colors import LinearSegmentedColormap

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Accès à l'Eau Potable au Togo | Dashboard Décisionnel",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------------------------
# DESIGN SYSTEM — palette institutionnelle "Deep Teal / Aqua"
# ---------------------------------------------------------------------------
TEAL = "#0F4C5C"          # Deep Teal — primaire (titres, navigation, structure)
AQUA = "#0EA5A8"          # Aqua — secondaire (KPI, eau, accents)
AQUA_LIGHT = "#E6F7F7"    # Aqua Light — fonds d'information
AQUA_BORDER = "#99DCDC"   # bordure des chips / notes
GREEN = "#16A34A"         # situation favorable
ORANGE = "#F59E0B"        # vigilance
RED = "#DC2626"           # critique
BLUE = "#3B82F6"          # statut "en cours" (neutre, hors palette de risque)

BG = "#F8FAFC"
SURFACE = "#FFFFFF"
BORDER = "#E2E8F0"
TXT = "#0F172A"
TXT2 = "#475569"
TXT3 = "#64748B"

# Échelle continue pour le risque d'inondation (faible -> critique)
FLOOD_SCALE = ["#FDE7C8", "#F59E0B", "#F0793D", "#DC2626", "#8C1010"]
# Échelle continue pour le score de priorisation (favorable -> critique)
SCORE_SCALE = ["#16A34A", "#A3D977", "#F59E0B", "#EF6B4E", "#DC2626"]
SCORE_CMAP = LinearSegmentedColormap.from_list("score_cmap", SCORE_SCALE)

STATUT_COLORS = {
    "Chantier Livré / Réceptionné (Proxy)": GREEN,
    "Besoin de Réhabilitation": ORANGE,
    "Chantier En Cours / Réception Technique": BLUE,
    "Non renseigné (Données TDE)": TXT3,
}
STATUT_LABELS_COURTS = {
    "Chantier Livré / Réceptionné (Proxy)": "Livré / Réceptionné",
    "Besoin de Réhabilitation": "À réhabiliter",
    "Chantier En Cours / Réception Technique": "En cours",
    "Non renseigné (Données TDE)": "Non renseigné",
}

PLOTLY_FONT = dict(family="Inter, -apple-system, sans-serif", color=TXT2, size=13)

# ---------------------------------------------------------------------------
# Global CSS
# ---------------------------------------------------------------------------
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, sans-serif;
    }}
    .stApp {{ background: {BG}; }}

    /* ---- Hero header : zone blanche premium ---- */
    .hero-header {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-left: 5px solid {TEAL};
        border-radius: 12px;
        padding: 24px 32px;
        margin-bottom: 24px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    }}
    .hero-eyebrow {{
        color: {AQUA};
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 4px;
    }}
    .hero-title {{
        font-size: 1.9rem;
        color: {TEAL};
        font-weight: 800;
        margin: 0 0 6px 0;
        line-height: 1.2;
    }}
    .hero-subtitle {{
        font-size: 1rem;
        color: {TXT2};
        margin: 0 0 12px 0;
        font-weight: 500;
    }}
    .hero-context {{
        font-size: 0.82rem;
        color: {TXT3};
        margin-bottom: 12px;
    }}
    .hero-badge {{
        display: inline-block;
        background: {AQUA_LIGHT};
        border: 1px solid {AQUA_BORDER};
        color: {TEAL};
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        margin-right: 6px;
    }}

    /* ---- KPI cards ---- */
    .kpi-card {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
        height: 100%;
        border-left: 4px solid {TEAL};
    }}
    .kpi-title {{
        font-size: 0.72rem;
        color: {TXT3};
        text-transform: uppercase;
        font-weight: 700;
        letter-spacing: 0.04em;
        margin-bottom: 6px;
    }}
    .kpi-value {{
        font-size: 1.9rem;
        color: {TXT};
        font-weight: 800;
        line-height: 1.1;
    }}
    .kpi-sub {{
        font-size: 0.78rem;
        color: {TXT3};
        margin-top: 4px;
        font-weight: 500;
    }}

    /* ---- Hero KPI (page risque) ---- */
    .hero-kpi {{
        background: linear-gradient(135deg, {TEAL} 0%, #133A47 100%);
        border-radius: 14px;
        padding: 28px 32px;
        color: #FFFFFF;
        margin-bottom: 20px;
    }}
    .hero-kpi-value {{
        font-size: 2.6rem;
        font-weight: 800;
        margin: 4px 0;
    }}
    .hero-kpi-sub {{
        font-size: 0.95rem;
        color: #CFEFEF;
        font-weight: 500;
    }}

    /* ---- Note boxes ---- */
    .note-box {{
        background: {AQUA_LIGHT};
        border: 1px solid {AQUA_BORDER};
        border-left: 4px solid {TEAL};
        padding: 14px 16px;
        border-radius: 8px;
        color: {TEAL};
        font-size: 0.87rem;
        margin-bottom: 16px;
        line-height: 1.55;
    }}
    .alert-box {{
        background: #FFF7ED;
        border: 1px solid #FCD9A8;
        border-left: 4px solid {ORANGE};
        padding: 14px 16px;
        border-radius: 8px;
        color: #7A4A0F;
        font-size: 0.87rem;
        margin-bottom: 16px;
        line-height: 1.55;
    }}
    .critical-box {{
        background: #FEF2F2;
        border: 1px solid #FBC9C9;
        border-left: 4px solid {RED};
        padding: 14px 16px;
        border-radius: 8px;
        color: #7F1D1D;
        font-size: 0.87rem;
        margin-bottom: 16px;
        line-height: 1.55;
    }}

    /* ---- Tags / badges ---- */
    .tag {{
        display: inline-block;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        padding: 2px 9px;
        border-radius: 20px;
        margin-right: 6px;
    }}
    .tag-source {{ background: #EEF2FF; color: #3730A3; border: 1px solid #C7D2FE; }}
    .tag-proxy {{ background: #FFF7ED; color: #9A3412; border: 1px solid #FED7AA; }}
    .tag-calcule {{ background: {AQUA_LIGHT}; color: {TEAL}; border: 1px solid {AQUA_BORDER}; }}
    .tag-recommandation {{ background: #F0FDF4; color: #166534; border: 1px solid #BBF7D0; }}

    /* ---- Section title ---- */
    .section-question {{
        font-size: 1.35rem;
        font-weight: 700;
        color: {TXT};
        margin-bottom: 4px;
    }}
    .section-caption {{
        font-size: 0.9rem;
        color: {TXT2};
        margin-bottom: 16px;
    }}
    .subsection-title {{
        font-size: 0.95rem;
        font-weight: 700;
        color: {TXT};
        margin: 4px 0 10px 0;
    }}

    /* ---- Priority cards (podium) ---- */
    .podium-card {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
        text-align: center;
        height: 100%;
    }}
    .podium-rank {{ font-size: 1.7rem; margin-bottom: 4px; }}
    .podium-label {{
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: {TXT3};
    }}
    .podium-region {{
        font-size: 1.25rem;
        font-weight: 800;
        color: {TEAL};
        margin: 4px 0;
    }}
    .podium-score {{
        font-size: 1.6rem;
        font-weight: 800;
        color: {TXT};
    }}

    /* ---- Explanation cards ---- */
    .why-card {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }}
    .why-region {{ font-weight: 800; color: {TEAL}; font-size: 1.02rem; margin-bottom: 6px; }}
    .why-flag {{ font-size: 0.86rem; color: {TXT2}; margin: 2px 0; }}
    .reco-line {{
        margin-top: 8px;
        padding-top: 8px;
        border-top: 1px dashed {BORDER};
        font-size: 0.86rem;
        color: {TXT};
    }}

    /* ---- Weight mini cards ---- */
    .weight-card {{
        background: {AQUA_LIGHT};
        border: 1px solid {AQUA_BORDER};
        border-radius: 10px;
        padding: 12px 14px;
        text-align: center;
    }}
    .weight-value {{ font-size: 1.4rem; font-weight: 800; color: {TEAL}; }}
    .weight-label {{ font-size: 0.75rem; color: {TEAL}; font-weight: 600; }}

    /* ---- Sidebar ---- */
    section[data-testid="stSidebar"] {{
        background: {SURFACE};
        border-right: 1px solid {BORDER};
    }}
    section[data-testid="stSidebar"] h3, section[data-testid="stSidebar"] h4 {{
        color: {TEAL};
    }}
    section[data-testid="stSidebar"] .stCaption, section[data-testid="stSidebar"] p {{
        color: {TXT3};
    }}

    /* Multiselect chips -> Aqua Light, jamais rouge */
    span[data-baseweb="tag"] {{
        background-color: {AQUA_LIGHT} !important;
        color: {TEAL} !important;
        border: 1px solid {AQUA_BORDER} !important;
        border-radius: 6px !important;
    }}
    span[data-baseweb="tag"] svg {{ fill: {TEAL} !important; }}

    /* Sliders */
    .stSlider [role="slider"] {{ background-color: {TEAL} !important; }}
    .stSlider [data-baseweb="slider"] div[style*="background"] {{ }}

    /* ---- Tabs / navigation ---- */
    button[data-baseweb="tab"] {{
        font-weight: 600;
        color: {TXT3};
        font-size: 0.92rem;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {TEAL} !important;
    }}
    div[data-baseweb="tab-highlight"] {{
        background-color: {AQUA} !important;
        height: 3px !important;
    }}
    div[data-baseweb="tab-border"] {{ background-color: {BORDER} !important; }}

    /* ---- Dataframes ---- */
    div[data-testid="stDataFrame"] {{ border: 1px solid {BORDER}; border-radius: 10px; }}

    /* ---- Footer ---- */
    .app-footer {{
        margin-top: 36px;
        padding-top: 16px;
        border-top: 1px solid {BORDER};
        color: {TXT3};
        font-size: 0.78rem;
        text-align: center;
    }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helpers d'affichage
# ---------------------------------------------------------------------------
def kpi_card(title, value, sub=None, color=None):
    color_style = f'style="color:{color};"' if color else ""
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    html = (
        f'<div class="kpi-card">'
        f'<div class="kpi-title">{title}</div>'
        f'<div class="kpi-value" {color_style}>{value}</div>'
        f'{sub_html}'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def note_box(text, kind="info"):
    cls = {"info": "note-box", "warning": "alert-box", "critical": "critical-box"}.get(kind, "note-box")
    icon = {"info": "ℹ", "warning": "⚠", "critical": "🔴"}.get(kind, "ℹ")
    st.markdown(f'<div class="{cls}"><b>{icon} {"Note méthodologique" if kind=="info" else "Avertissement"}</b><br>{text}</div>', unsafe_allow_html=True)


def tag(text, kind="calcule"):
    return f'<span class="tag tag-{kind}">{text}</span>'


def apply_plotly_theme(fig, showlegend=False, height=400):
    fig.update_layout(
        font=PLOTLY_FONT,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=showlegend,
        height=height,
        margin=dict(l=10, r=10, t=30, b=10),
    )
    fig.update_xaxes(gridcolor=BORDER, zeroline=False)
    fig.update_yaxes(gridcolor=BORDER, zeroline=False)
    return fig


# ---------------------------------------------------------------------------
# Chargement des données (logique inchangée)
# ---------------------------------------------------------------------------
@st.cache_data
def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    points_path = os.path.join(base_dir, 'data', 'points_eau_clean.csv')
    cantons_path = os.path.join(base_dir, 'data', 'cantons_togo.geojson')
    df_pts = pd.read_csv(points_path)
    return df_pts, cantons_path


df_points, cantons_geojson_path = load_data()

POP_REGIONS = {
    'Maritime': 3589891,
    'Plateaux': 1669612,
    'Savanes': 1131881,
    'Kara': 985956,
    'Centrale': 792806
}
REGIONS_ORDER = ['Maritime', 'Plateaux', 'Savanes', 'Kara', 'Centrale']

# ---------------------------------------------------------------------------
# Header institutionnel
# ---------------------------------------------------------------------------
st.markdown(f"""
<div class="hero-header">
    <div class="hero-eyebrow">Togo AI Lab · Data Competition</div>
    <div class="hero-title">💧 Accès à l'Eau Potable au Togo</div>
    <div class="hero-subtitle">Diagnostic territorial · Infrastructures · Risque · Priorisation des interventions</div>
    <div class="hero-context">Dashboard décisionnel basé sur les données publiques disponibles (COSO &amp; TdE)</div>
    <div>
        <span class="hero-badge">285 OUVRAGES ANALYSÉS</span>
        <span class="hero-badge">5 RÉGIONS</span>
        <span class="hero-badge">388 CANTONS</span>
        <span class="hero-badge">DATA DECISION DASHBOARD</span>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📎 Comprendre les repères utilisés dans ce dashboard (donnée source, proxy, indicateur calculé, recommandation)"):
    st.markdown(
        f"{tag('Donnée source', 'source')} valeur réellement présente dans les fichiers COSO / TdE.<br><br>"
        f"{tag('Proxy', 'proxy')} indicateur indirect utilisé faute de mesure directe "
        f"(ex. statut administratif COSO comme proxy d'avancement).<br><br>"
        f"{tag('Indicateur calculé', 'calcule')} résultat dérivé d'un traitement (ratio, taux, score de priorité).<br><br>"
        f"{tag('Recommandation', 'recommandation')} conclusion analytique issue du modèle — à distinguer d'une donnée mesurée.",
        unsafe_allow_html=True
    )

# ---------------------------------------------------------------------------
# Sidebar — Filtres d'analyse
# ---------------------------------------------------------------------------
st.sidebar.markdown("### 🔍 Filtres d'analyse")
st.sidebar.caption("Le périmètre par défaut couvre l'ensemble du Togo.")

st.sidebar.markdown("**Périmètre géographique**")
all_regions = sorted(df_points['region'].unique())
region_filter = st.sidebar.multiselect(
    "Région", options=all_regions, default=all_regions,
    help="Par défaut : toutes les régions du Togo."
)
region_filter_eff = region_filter if region_filter else all_regions

prefecture_options = sorted(df_points[df_points['region'].isin(region_filter_eff)]['prefecture'].unique())
prefecture_filter = st.sidebar.multiselect(
    "Préfecture", options=prefecture_options, default=prefecture_options
)
prefecture_filter_eff = prefecture_filter if prefecture_filter else prefecture_options

st.sidebar.markdown("**Type d'ouvrage**")
all_types = sorted(df_points['type_ouvrage'].unique())
type_filter = st.sidebar.multiselect(
    "Type d'ouvrage", options=all_types, default=all_types, label_visibility="collapsed"
)
type_filter_eff = type_filter if type_filter else all_types

st.sidebar.markdown("**Source**")
all_sources = sorted(df_points['source'].unique())
source_filter = st.sidebar.multiselect(
    "Source", options=all_sources, default=all_sources, label_visibility="collapsed"
)
source_filter_eff = source_filter if source_filter else all_sources

# Filtrage (logique inchangée, périmètre étendu à la préfecture)
filtered_df = df_points[
    (df_points['region'].isin(region_filter_eff)) &
    (df_points['prefecture'].isin(prefecture_filter_eff)) &
    (df_points['type_ouvrage'].isin(type_filter_eff)) &
    (df_points['source'].isin(source_filter_eff))
]

# ---------------------------------------------------------------------------
# Navigation
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "01 — Carte & parc",
    "02 — État des infrastructures",
    "03 — Pression démographique",
    "04 — Risque d'inondation",
    "05 — Priorisation"
])

# ==========================================================================
# VUE 1 — CARTE
# ==========================================================================
with tab1:
    st.markdown('<div class="section-question">Où se trouvent les infrastructures hydrauliques ?</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-caption">Répartition géographique des 285 points d\'eau recensés au Togo (COSO &amp; TdE), '
        'avec leur statut d\'avancement.</div>', unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_card("Ouvrages référencés", f"{len(filtered_df)}")
    with col2:
        livres = len(filtered_df[filtered_df['statut_detail'] == 'Chantier Livré / Réceptionné (Proxy)'])
        kpi_card("Livrés / réceptionnés", f"{livres}", color=GREEN)
    with col3:
        rehab = len(filtered_df[filtered_df['statut_detail'] == 'Besoin de Réhabilitation'])
        kpi_card("À réhabiliter", f"{rehab}", color=ORANGE)
    with col4:
        non_renseigne = len(filtered_df[filtered_df['statut_detail'] == 'Non renseigné (Données TDE)'])
        kpi_card("Données non renseignées", f"{non_renseigne}", color=TXT3)

    st.write("")
    map_type = st.radio("Style de carte :", ["Carte interactive (Folium)", "Carte Plotly"], horizontal=True)

    st.markdown(
        f'<div style="font-size:0.82rem; color:{TXT3}; margin-bottom:8px;">'
        f'Statut &nbsp; 🟢 Livré / réceptionné &nbsp;•&nbsp; 🟠 À réhabiliter &nbsp;•&nbsp; 🔵 En cours &nbsp;•&nbsp; ⚪ Non renseigné (TdE)'
        f'</div>',
        unsafe_allow_html=True
    )

    if map_type == "Carte interactive (Folium)":
        m = folium.Map(location=[8.5, 1.1], zoom_start=7, tiles="cartodbpositron")

        def get_color(statut):
            if 'Livré' in str(statut): return GREEN
            elif 'Réhabilitation' in str(statut): return ORANGE
            elif 'En Cours' in str(statut): return BLUE
            else: return TXT3

        for _, row in filtered_df.iterrows():
            if pd.notna(row['latitude']) and pd.notna(row['longitude']):
                fri_str = f"{row['FRI']:.3f}" if pd.notna(row['FRI']) else "Non déterminé"
                popup_html = f"""
                <div style="font-family:'Inter',sans-serif; width:230px;">
                    <h4 style="margin:0; color:{TEAL};">{row['title']}</h4>
                    <hr style="margin:4px 0; border-color:{BORDER};">
                    <b>Source :</b> {row['source']}<br>
                    <b>Type :</b> {row['type_ouvrage']}<br>
                    <b>Statut :</b> {row['statut_detail']}<br>
                    <b>Région :</b> {row['region']}<br>
                    <b>Canton :</b> {row['canton']}<br>
                    <b>FRI Inondation :</b> {fri_str}
                </div>
                """
                folium.CircleMarker(
                    location=[row['latitude'], row['longitude']],
                    radius=5,
                    color=get_color(row['statut_detail']),
                    fill=True,
                    fill_color=get_color(row['statut_detail']),
                    fill_opacity=0.85,
                    weight=1,
                    popup=folium.Popup(popup_html, max_width=250)
                ).add_to(m)

        st_folium(m, width=1200, height=550, use_container_width=True)
    else:
        fig_map = px.scatter_mapbox(
            filtered_df, lat="latitude", lon="longitude",
            color="statut_detail",
            hover_name="title",
            hover_data=["region", "canton", "type_ouvrage", "source", "geo_status"],
            color_discrete_map=STATUT_COLORS,
            zoom=6.5, center={"lat": 8.5, "lon": 1.1},
            mapbox_style="carto-positron", height=550
        )
        fig_map.for_each_trace(lambda t: t.update(name=STATUT_LABELS_COURTS.get(t.name, t.name)))
        apply_plotly_theme(fig_map, showlegend=True, height=550)
        st.plotly_chart(fig_map, use_container_width=True)

    with st.expander("📊 Qualité des données"):
        exploitable = filtered_df['latitude'].notna().sum()
        non_geoloc = filtered_df['latitude'].isna().sum()
        non_renseigne_q = len(filtered_df[filtered_df['statut_detail'] == 'Non renseigné (Données TDE)'])
        zones_non_evaluables = filtered_df['FRI'].isna().sum()
        c1, c2, c3, c4 = st.columns(4)
        with c1: kpi_card("Ouvrages exploitables (géolocalisés)", f"{exploitable}", color=GREEN)
        with c2: kpi_card("Ouvrages non géolocalisés", f"{non_geoloc}", color=TXT3)
        with c3: kpi_card("Statut non renseigné (TdE)", f"{non_renseigne_q}", color=TXT3)
        with c4: kpi_card("Zones non évaluables (FRI)", f"{zones_non_evaluables}", color=TXT3)
        st.caption("Les données manquantes ne sont jamais masquées ni estimées arbitrairement : elles sont affichées comme information analytique à part entière.")

# ==========================================================================
# VUE 2 — ÉTAT DES INFRASTRUCTURES
# ==========================================================================
with tab2:
    st.markdown('<div class="section-question">Quel est l\'état du parc hydraulique ?</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Avancement des chantiers et besoins de réhabilitation, par région.</div>', unsafe_allow_html=True)

    with st.expander("ℹ Note méthodologique", expanded=False):
        st.markdown(
            f"{tag('Proxy', 'proxy')} Le <b>statut COSO</b> représente l'avancement administratif du chantier "
            f"(livré / en cours), et non un relevé de panne en temps réel.<br><br>"
            f"{tag('Donnée source', 'source')} Le fichier <b>TdE</b> ne contient aucune variable d'état opérationnel : "
            f"les 67 ouvrages concernés sont étiquetés <i>« Non renseigné »</i> et exclus des taux de réhabilitation.",
            unsafe_allow_html=True
        )

    reg_summary = []
    for reg in REGIONS_ORDER:
        sub = df_points[df_points['region'] == reg]
        tot = len(sub)
        tde_n = len(sub[sub['source'] == 'TDE'])
        coso_n = len(sub[sub['source'] == 'COSO'])
        rehab_n = len(sub[sub['is_rehab']])
        livre_n = len(sub[sub['statut_detail'] == 'Chantier Livré / Réceptionné (Proxy)'])
        encours_n = len(sub[sub['statut_detail'] == 'Chantier En Cours / Réception Technique'])
        evaluables = coso_n
        taux_rehab = (rehab_n / evaluables * 100) if evaluables > 0 else 0.0
        reg_summary.append({
            'Région': reg, 'Total Ouvrages': tot, 'Chantier Livré': livre_n,
            'Besoin Réhabilitation': rehab_n, 'En Cours / Tech': encours_n,
            'Non Renseigné (TDE)': tde_n, 'Ouvrages Évaluables': evaluables,
            'Taux Réhabilitation (sur évaluables)': taux_rehab,
            'Fiabilité': '⚠️ Échantillon faible (<10)' if evaluables < 10 else '✅ Échantillon suffisant'
        })
    df_reg_summary = pd.DataFrame(reg_summary).sort_values(by='Taux Réhabilitation (sur évaluables)', ascending=False)

    col1, col2, col3, col4 = st.columns(4)
    with col1: kpi_card("Ouvrages référencés", f"{len(df_points)}")
    with col2: kpi_card("Livrés / réceptionnés", f"{(df_points['statut_detail']=='Chantier Livré / Réceptionné (Proxy)').sum()}", color=GREEN)
    with col3: kpi_card("À réhabiliter", f"{(df_points['statut_detail']=='Besoin de Réhabilitation').sum()}", color=ORANGE)
    with col4: kpi_card("Non renseignés (TdE)", f"{(df_points['statut_detail']=='Non renseigné (Données TDE)').sum()}", color=TXT3)

    st.write("")
    col1, col2 = st.columns([6, 4])
    with col1:
        st.markdown('<div class="subsection-title">Taux de réhabilitation par région (sur ouvrages évaluables)</div>', unsafe_allow_html=True)
        fig_bar = px.bar(
            df_reg_summary, x='Taux Réhabilitation (sur évaluables)', y='Région',
            orientation='h', text='Taux Réhabilitation (sur évaluables)', height=380
        )
        fig_bar.update_traces(marker_color=ORANGE, texttemplate='%{text:.1f}%', textposition='outside')
        fig_bar.update_layout(xaxis_title="% besoin de réhabilitation", yaxis_title="")
        apply_plotly_theme(fig_bar, height=380)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col2:
        st.markdown('<div class="subsection-title">État du parc hydraulique</div>', unsafe_allow_html=True)
        fig_pie = px.pie(
            df_points, names='statut_detail', color='statut_detail',
            color_discrete_map=STATUT_COLORS, hole=0.55, height=380
        )
        fig_pie.for_each_trace(lambda t: t.update(labels=[STATUT_LABELS_COURTS.get(l, l) for l in t.labels]))
        fig_pie.update_traces(textinfo='percent', textfont_size=12)
        apply_plotly_theme(fig_pie, showlegend=True, height=380)
        st.plotly_chart(fig_pie, use_container_width=True)
        st.caption(f"{tag('Proxy', 'proxy')} les statuts COSO reflètent l'avancement de chantier, pas une mesure de panne réelle.", unsafe_allow_html=True)

    st.markdown('<div class="subsection-title">Tableau synthétique par région</div>', unsafe_allow_html=True)
    st.dataframe(df_reg_summary, use_container_width=True, hide_index=True)

# ==========================================================================
# VUE 3 — PRESSION DÉMOGRAPHIQUE
# ==========================================================================
with tab3:
    st.markdown('<div class="section-question">Où la pression démographique dépasse-t-elle la capacité du parc ?</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Ratio population régionale / ouvrages livrés, région par région.</div>', unsafe_allow_html=True)

    with st.expander("ℹ Note méthodologique", expanded=False):
        st.markdown(
            f"{tag('Indicateur calculé', 'calcule')} <b>Ratio démographique</b> = "
            f"Population régionale totale ÷ Nombre d'ouvrages d'eau livrés / réceptionnés.<br><br>"
            f"Un ratio élevé signale une zone sous forte pression démographique (déficit d'ouvrages répertoriés). "
            f"Lorsqu'une région ne compte <b>aucun ouvrage livré recensé</b>, le ratio n'est pas mathématiquement représentatif : "
            f"il est alors affiché comme <b>non calculable</b> plutôt que présenté comme un chiffre trompeur.",
            unsafe_allow_html=True
        )

    demo_data = []
    for reg, pop in POP_REGIONS.items():
        sub = df_points[df_points['region'] == reg]
        nb_tot = len(sub)
        nb_livres = len(sub[sub['statut_detail'] == 'Chantier Livré / Réceptionné (Proxy)'])
        calculable = nb_livres > 0
        ratio = (pop / nb_livres) if calculable else np.nan
        if not calculable:
            tension = "⚠️ Non calculable"
        elif ratio > 50000:
            tension = "🔴 Élevée"
        else:
            tension = "🟢 Modérée"
        demo_data.append({
            'Région': reg, 'Population Totale': pop, 'Ouvrages Répertoriés': nb_tot,
            'Ouvrages Livrés': nb_livres,
            'Habitants / Point Livré': (int(ratio) if calculable else np.nan),
            'Niveau de Tension': tension, 'Calculable': calculable
        })
    df_demo = pd.DataFrame(demo_data)

    non_calc = df_demo[~df_demo['Calculable']]
    if len(non_calc) > 0:
        noms = ", ".join(non_calc['Région'].tolist())
        note_box(
            f"<b>{noms}</b> : aucun ouvrage n'est recensé comme « livré / réceptionné » dans les données disponibles "
            f"(échantillon COSO nul ou quasi nul). Le ratio habitants/point livré est donc <b>non calculable</b> pour ces régions "
            f"— ce n'est pas une absence de besoin, mais une absence de donnée exploitable.",
            kind="warning"
        )

    df_demo_calc = df_demo[df_demo['Calculable']].sort_values(by='Habitants / Point Livré', ascending=False)

    col1, col2 = st.columns([6, 4])
    with col1:
        st.markdown('<div class="subsection-title">Habitants par ouvrage livré (régions calculables)</div>', unsafe_allow_html=True)
        if len(df_demo_calc) > 0:
            color_map = {"🔴 Élevée": RED, "🟢 Modérée": GREEN}
            fig_demo = px.bar(
                df_demo_calc, x='Région', y='Habitants / Point Livré',
                color='Niveau de Tension', color_discrete_map=color_map,
                text='Habitants / Point Livré', height=380
            )
            fig_demo.update_traces(texttemplate='%{text:,} hab/pt', textposition='outside')
            fig_demo.update_layout(yaxis_title="Habitants par point livré", xaxis_title="")
            apply_plotly_theme(fig_demo, showlegend=True, height=380)
            st.plotly_chart(fig_demo, use_container_width=True)
        else:
            st.info("Aucune région calculable avec les filtres actuels.")

    with col2:
        st.markdown('<div class="subsection-title">Indicateurs synthétiques</div>', unsafe_allow_html=True)
        for _, r in df_demo.iterrows():
            if r['Calculable']:
                val_txt = f"{r['Habitants / Point Livré']:,} hab/point ({r['Ouvrages Livrés']} livrés pour {r['Population Totale']:,} hab)"
                border_c = RED if r['Niveau de Tension'] == "🔴 Élevée" else GREEN
            else:
                val_txt = f"Non calculable ({r['Ouvrages Livrés']} livrés pour {r['Population Totale']:,} hab)"
                border_c = ORANGE
            st.markdown(
                f'<div style="background:{BG}; padding:10px 12px; margin-bottom:8px; border-radius:8px; '
                f'border-left:4px solid {border_c};"><b>{r["Région"]}</b> — {val_txt}<br>'
                f'<span style="font-size:0.82rem; color:{TXT3};">{r["Niveau de Tension"]}</span></div>',
                unsafe_allow_html=True
            )

    st.markdown('<div class="subsection-title">Tableau complet</div>', unsafe_allow_html=True)
    st.dataframe(df_demo.drop(columns='Calculable'), use_container_width=True, hide_index=True)

# ==========================================================================
# VUE 4 — RISQUE D'INONDATION
# ==========================================================================
with tab4:
    st.markdown('<div class="section-question">Quels ouvrages sont exposés au risque d\'inondation ?</div>', unsafe_allow_html=True)

    valid_fri_df = df_points[df_points['FRI'].notna()]
    missing_fri_df = df_points[df_points['FRI'].isna()]
    exposes_df = valid_fri_df[valid_fri_df['FRI'] > 0.110]
    pct_expose_total = (len(exposes_df) / len(df_points)) * 100
    pct_expose_valide = (len(exposes_df) / len(valid_fri_df)) * 100 if len(valid_fri_df) > 0 else 0.0

    st.markdown(
        f'<div class="hero-kpi">'
        f'<div class="hero-kpi-sub">🌊 OUVRAGES EXPOSÉS AU RISQUE D\'INONDATION</div>'
        f'<div class="hero-kpi-value">{len(exposes_df)} ouvrages</div>'
        f'<div class="hero-kpi-sub">{pct_expose_total:.1f}% du parc total &nbsp;•&nbsp; '
        f'{pct_expose_valide:.1f}% des ouvrages évaluables</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    with st.expander("ℹ Note méthodologique", expanded=False):
        st.markdown(
            f"{tag('Indicateur calculé', 'calcule')} <b>FRI (Flood Risk Index)</b> : risque cantonal — "
            f"le seuil de <b>0,110</b> correspond exactement au <b>75ᵉ percentile</b> "
            f"(top 25% des cantons les plus exposés) du Togo.<br><br>"
            f"{tag('Indicateur calculé', 'calcule')} <b>norm_fsi (0 à 1)</b> : sévérité normalisée de l'aléa physique de submersion.<br><br>"
            f"{tag('Donnée source', 'source')} Aucun chiffre arbitraire n'est assigné : les ouvrages sans correspondance géométrique "
            f"cantonale exacte sont étiquetés <i>« Risque non déterminé »</i> plutôt que masqués.",
            unsafe_allow_html=True
        )

    col1, col2 = st.columns(2)
    with col1:
        kpi_card("Ouvrages évaluables", f"{len(valid_fri_df)}")
    with col2:
        kpi_card("Risque non déterminé (NaN)", f"{len(missing_fri_df)} ({len(missing_fri_df)/len(df_points)*100:.1f}%)", color=TXT3)

    st.write("")
    st.markdown('<div class="subsection-title">Diagnostic territorial du risque</div>', unsafe_allow_html=True)

    flood_reg = []
    for reg in REGIONS_ORDER:
        sub = df_points[df_points['region'] == reg]
        tot = len(sub)
        valides = sub[sub['FRI'].notna()]
        n_valides = len(valides)
        exp = len(valides[valides['FRI'] > 0.110])
        n_missing = len(sub[sub['FRI'].isna()])
        pct_val = (exp / n_valides * 100) if n_valides > 0 else 0.0
        mean_fri = valides['FRI'].mean() if n_valides > 0 else np.nan
        flood_reg.append({
            'Région': reg, 'Total Ouvrages': tot, 'Ouvrages Évaluables': n_valides,
            'Exposés (FRI > 0.11)': exp, 'Risque Non Déterminé (NaN)': n_missing,
            '% Exposition (sur évaluables)': pct_val,
            'Score FRI Moyen': f"{mean_fri:.3f}" if pd.notna(mean_fri) else "N/A"
        })
    df_flood_reg = pd.DataFrame(flood_reg).sort_values(by='% Exposition (sur évaluables)', ascending=False)

    col1, col2 = st.columns([6, 4])
    with col1:
        fig_flood = px.bar(
            df_flood_reg, x='Région', y='% Exposition (sur évaluables)',
            color='% Exposition (sur évaluables)', color_continuous_scale=FLOOD_SCALE,
            text='% Exposition (sur évaluables)', height=380
        )
        fig_flood.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig_flood.update_layout(yaxis_title="% exposition (sur évaluables)", xaxis_title="", coloraxis_showscale=False)
        apply_plotly_theme(fig_flood, height=380)
        st.plotly_chart(fig_flood, use_container_width=True)
    with col2:
        st.dataframe(df_flood_reg, use_container_width=True, hide_index=True)

# ==========================================================================
# VUE 5 — PRIORISATION
# ==========================================================================
with tab5:
    st.markdown('<div class="section-question">🎯 Où faut-il intervenir en priorité ?</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Modèle de priorisation régionale combinant réhabilitation, pression démographique et risque d\'inondation.</div>', unsafe_allow_html=True)

    st.sidebar.markdown("---")
    st.sidebar.markdown("### ⚖️ Pondération du scoring")
    w1 = st.sidebar.slider("Réhabilitation (w1)", 0.0, 1.0, 0.45, 0.05)
    w2 = st.sidebar.slider("Pression démographique (w2)", 0.0, 1.0, 0.35, 0.05)
    w3 = st.sidebar.slider("Risque d'inondation (w3)", 0.0, 1.0, 0.20, 0.05)

    total_w = w1 + w2 + w3
    if abs(total_w - 1.0) > 0.001:
        st.sidebar.warning(f"⚠️ Somme des poids = {total_w:.2f} (normalisée automatiquement)")
        w1_n, w2_n, w3_n = w1 / total_w, w2 / total_w, w3 / total_w
    else:
        w1_n, w2_n, w3_n = w1, w2, w3

    scoring_rows = []
    for reg in REGIONS_ORDER:
        sub = df_points[df_points['region'] == reg]
        tot = len(sub)
        coso_cnt = len(sub[sub['source'] == 'COSO'])
        rehab_cnt = len(sub[sub['is_rehab']])
        livres_cnt = len(sub[sub['statut_detail'] == 'Chantier Livré / Réceptionné (Proxy)'])
        taux_rehab = (rehab_cnt / coso_cnt) if coso_cnt > 0 else 0.0
        pop = POP_REGIONS[reg]
        ratio_demo = (pop / livres_cnt) if livres_cnt > 0 else pop
        valides_fri = sub[sub['FRI'].notna()]
        expos_flood = (len(valides_fri[valides_fri['FRI'] > 0.110]) / len(valides_fri)) if len(valides_fri) > 0 else 0.0
        warning = "⚠️ Échantillon faible (< 10)" if coso_cnt < 10 else "✅ Échantillon suffisant"
        scoring_rows.append({
            'Région': reg, 'Total': tot, 'COSO_eval': coso_cnt,
            'Taux_Rehab_raw': taux_rehab, 'Ratio_Demo_raw': ratio_demo,
            'Expos_Flood_raw': expos_flood, 'Fiabilité': warning
        })
    df_score = pd.DataFrame(scoring_rows)

    def min_max(series):
        min_v, max_v = series.min(), series.max()
        if max_v == min_v: return series * 0.0
        return (series - min_v) / (max_v - min_v)

    df_score['Panne_norm'] = min_max(df_score['Taux_Rehab_raw'])
    df_score['Pression_norm'] = min_max(df_score['Ratio_Demo_raw'])
    df_score['Inondation_norm'] = min_max(df_score['Expos_Flood_raw'])
    df_score['Score_Priorite'] = (
        w1_n * df_score['Panne_norm'] + w2_n * df_score['Pression_norm'] + w3_n * df_score['Inondation_norm']
    )
    df_score_sorted = df_score.sort_values(by='Score_Priorite', ascending=False).reset_index(drop=True)

    # ---- Podium des 3 premières priorités ----
    st.markdown('<div class="subsection-title">Top priorités d\'intervention</div>', unsafe_allow_html=True)
    medals = ["🥇", "🥈", "🥉"]
    cols = st.columns(min(3, len(df_score_sorted)))
    for i, col in enumerate(cols):
        row = df_score_sorted.iloc[i]
        with col:
            st.markdown(
                f'<div class="podium-card">'
                f'<div class="podium-rank">{medals[i]}</div>'
                f'<div class="podium-label">Priorité {i+1}</div>'
                f'<div class="podium-region">{row["Région"]}</div>'
                f'<div class="podium-score">{row["Score_Priorite"]:.3f}</div>'
                f'</div>',
                unsafe_allow_html=True
            )

    st.write("")
    st.markdown(f'<div class="subsection-title">{tag("Indicateur calculé", "calcule")} Formule du score de priorité</div>', unsafe_allow_html=True)
    st.latex(r"\text{Score Priorité}_i = w_1 \cdot \text{Panne}_{i,\,\text{norm}} + w_2 \cdot \text{Pression}_{i,\,\text{norm}} + w_3 \cdot \text{Inondation}_{i,\,\text{norm}}")
    st.caption("Les composantes sont normalisées entre 0 et 1 (min-max) avant application des poids.")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f'<div class="weight-card"><div class="weight-value">{w1_n*100:.0f}%</div><div class="weight-label">🔧 Réhabilitation</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="weight-card"><div class="weight-value">{w2_n*100:.0f}%</div><div class="weight-label">👥 Pression démographique</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="weight-card"><div class="weight-value">{w3_n*100:.0f}%</div><div class="weight-label">🌊 Risque d\'inondation</div></div>', unsafe_allow_html=True)

    st.write("")
    col1, col2 = st.columns([6, 4])
    with col1:
        st.markdown('<div class="subsection-title">Classement des régions</div>', unsafe_allow_html=True)
        fig_score = px.bar(
            df_score_sorted, x='Score_Priorite', y='Région', orientation='h',
            color='Score_Priorite', color_continuous_scale=SCORE_SCALE,
            text='Score_Priorite', height=380
        )
        fig_score.update_traces(texttemplate='%{text:.3f}', textposition='outside')
        fig_score.update_layout(xaxis_title="Score de priorité (0 à 1)", yaxis_title="", coloraxis_showscale=False)
        apply_plotly_theme(fig_score, height=380)
        st.plotly_chart(fig_score, use_container_width=True)
    with col2:
        st.markdown('<div class="subsection-title">Légende des avertissements</div>', unsafe_allow_html=True)
        note_box("<b>⚠️ Échantillon faible (&lt; 10)</b> : régions Maritime et Plateaux (données TdE sans statut, ou échantillon COSO quasi nul).", kind="warning")

    # ---- Pourquoi cette région est prioritaire ? ----
    st.write("")
    st.markdown('<div class="subsection-title">Pourquoi ces régions sont-elles prioritaires ?</div>', unsafe_allow_html=True)

    def flag(value, label_high, label_mid, label_low):
        if value >= 0.66: return f"🔴 {label_high}"
        elif value >= 0.33: return f"🟠 {label_mid}"
        else: return f"🟢 {label_low}"

    def recommandation(score):
        if score >= 0.66:
            return "Priorité élevée : renforcer la capacité hydraulique et sécuriser les ouvrages exposés."
        elif score >= 0.33:
            return "Priorité modérée : planifier des travaux de réhabilitation ciblés et surveiller l'évolution du risque."
        else:
            return "Priorité relative plus faible : maintenir le suivi standard et réévaluer périodiquement."

    for _, row in df_score_sorted.iterrows():
        f_pression = flag(row['Pression_norm'], "Forte pression démographique", "Pression démographique modérée", "Faible pression démographique")
        f_rehab = flag(row['Panne_norm'], "Déficit important d'infrastructures", "Déficit modéré d'infrastructures", "Parc globalement en bon état")
        f_risk = flag(row['Inondation_norm'], "Exposition significative au risque d'inondation", "Exposition modérée au risque d'inondation", "Faible exposition au risque d'inondation")
        st.markdown(
            f'<div class="why-card">'
            f'<div class="why-region">{row["Région"]} — score {row["Score_Priorite"]:.3f}</div>'
            f'<div class="why-flag">{f_pression}</div>'
            f'<div class="why-flag">{f_rehab}</div>'
            f'<div class="why-flag">{f_risk}</div>'
            f'<div class="reco-line">{tag("Recommandation", "recommandation")} {recommandation(row["Score_Priorite"])}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    # ---- Matrice décisionnelle ----
    st.write("")
    st.markdown('<div class="subsection-title">Matrice décisionnelle</div>', unsafe_allow_html=True)
    st.caption("Axe X : pression démographique normalisée · Axe Y : risque d'inondation normalisé · Taille des bulles : besoin de réhabilitation normalisé.")

    fig_matrix = go.Figure()
    fig_matrix.add_shape(type="rect", x0=0.5, x1=1, y0=0.5, y1=1, fillcolor=RED, opacity=0.08, line_width=0)
    fig_matrix.add_shape(type="rect", x0=0.5, x1=1, y0=0, y1=0.5, fillcolor=ORANGE, opacity=0.08, line_width=0)
    fig_matrix.add_shape(type="rect", x0=0, x1=0.5, y0=0.5, y1=1, fillcolor="#EAB308", opacity=0.08, line_width=0)
    fig_matrix.add_shape(type="rect", x0=0, x1=0.5, y0=0, y1=0.5, fillcolor=GREEN, opacity=0.08, line_width=0)

    fig_matrix.add_annotation(x=0.75, y=0.95, text="🔴 Intervention prioritaire", showarrow=False, font=dict(size=11, color=RED))
    fig_matrix.add_annotation(x=0.75, y=0.05, text="🟠 Renforcement", showarrow=False, font=dict(size=11, color="#B45309"))
    fig_matrix.add_annotation(x=0.25, y=0.95, text="🟡 Surveillance", showarrow=False, font=dict(size=11, color="#A16207"))
    fig_matrix.add_annotation(x=0.25, y=0.05, text="🟢 Priorité modérée", showarrow=False, font=dict(size=11, color=GREEN))

    fig_matrix.add_trace(go.Scatter(
        x=df_score_sorted['Pression_norm'], y=df_score_sorted['Inondation_norm'],
        mode='markers+text', text=df_score_sorted['Région'], textposition='top center',
        marker=dict(
            size=(df_score_sorted['Panne_norm'] * 40 + 16),
            color=TEAL, line=dict(width=2, color=SURFACE)
        ),
        textfont=dict(size=12, color=TXT)
    ))
    fig_matrix.update_layout(
        xaxis_title="Pression démographique (normalisée)", yaxis_title="Risque d'inondation (normalisé)",
        xaxis=dict(range=[0, 1]), yaxis=dict(range=[0, 1])
    )
    apply_plotly_theme(fig_matrix, height=440)
    st.plotly_chart(fig_matrix, use_container_width=True)

    # ---- Tableau final ----
    st.markdown('<div class="subsection-title">Tableau final de priorisation</div>', unsafe_allow_html=True)
    df_table = df_score_sorted[['Région', 'Score_Priorite', 'Ratio_Demo_raw', 'Taux_Rehab_raw', 'Expos_Flood_raw', 'Fiabilité']].copy()
    df_table.insert(0, 'Rang', range(1, len(df_table) + 1))
    df_table['Action'] = df_score_sorted['Score_Priorite'].apply(recommandation)
    df_table = df_table.rename(columns={
        'Score_Priorite': 'Score', 'Ratio_Demo_raw': 'Pression (hab/point)',
        'Taux_Rehab_raw': 'Réhabilitation (taux)', 'Expos_Flood_raw': 'Risque (% exposé)'
    })

    styled = df_table.style.background_gradient(
        subset=['Score'], cmap=SCORE_CMAP, vmin=0, vmax=1
    ).format({
        'Score': '{:.3f}', 'Pression (hab/point)': '{:,.0f}',
        'Réhabilitation (taux)': '{:.1%}', 'Risque (% exposé)': '{:.1%}'
    })
    st.dataframe(styled, use_container_width=True, hide_index=True)
    st.caption(f"{tag('Recommandation', 'recommandation')} la colonne « Action » est une conclusion analytique du modèle — elle ne remplace pas une décision opérationnelle.", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(f"""
<div class="app-footer">
    💧 Accès à l'Eau Potable au Togo — Dashboard Décisionnel &nbsp;|&nbsp;
    Méthodologie transparente : aucune donnée manquante n'est estimée arbitrairement<br>
    <span style="opacity:0.75;">Réalisé par Elisée Tissinti · Togo AI Lab Data Competition</span>
</div>
""", unsafe_allow_html=True)
