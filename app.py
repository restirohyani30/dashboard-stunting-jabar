import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import json
from theme.health_theme import register_health_theme, EXEC_PALETTE

# 1. Konfigurasi Halaman & Tema Kustom
st.set_page_config(
    page_title="Tugas UAS Visualisasi Data — Dashboard Stunting Jawa Barat (2014–2024)",
    page_icon="🏥",
    layout="wide"
)
register_health_theme()

# 2. Load GeoJSON Poligon Region Map 27 Kabupaten/Kota Jawa Barat (Lokal Offline)
@st.cache_data
def load_jabar_geojson():
    kode_map = {
        "BOGOR": "KABUPATEN BOGOR",
        "SUKABUMI": "KABUPATEN SUKABUMI",
        "CIANJUR": "KABUPATEN CIANJUR",
        "BANDUNG": "KABUPATEN BANDUNG",
        "GARUT": "KABUPATEN GARUT",
        "TASIKMALAYA": "KABUPATEN TASIKMALAYA",
        "CIAMIS": "KABUPATEN CIAMIS",
        "KUNINGAN": "KABUPATEN KUNINGAN",
        "CIREBON": "KABUPATEN CIREBON",
        "MAJALENGKA": "KABUPATEN MAJALENGKA",
        "SUMEDANG": "KABUPATEN SUMEDANG",
        "INDRAMAYU": "KABUPATEN INDRAMAYU",
        "SUBANG": "KABUPATEN SUBANG",
        "PURWAKARTA": "KABUPATEN PURWAKARTA",
        "KARAWANG": "KABUPATEN KARAWANG",
        "BEKASI": "KABUPATEN BEKASI",
        "BANDUNG BARAT": "KABUPATEN BANDUNG BARAT",
        "PANGANDARAN": "KABUPATEN PANGANDARAN",
        "KOTA BOGOR": "KOTA BOGOR",
        "KOTA SUKABUMI": "KOTA SUKABUMI",
        "KOTA BANDUNG": "KOTA BANDUNG",
        "KOTA CIREBON": "KOTA CIREBON",
        "KOTA BEKASI": "KOTA BEKASI",
        "KOTA DEPOK": "KOTA DEPOK",
        "KOTA CIMAHI": "KOTA CIMAHI",
        "KOTA TASIKMALAYA": "KOTA TASIKMALAYA",
        "KOTA BANJAR": "KOTA BANJAR"
    }

    try:
        with open("data/jawa_barat.geojson", "r", encoding="utf-8") as f:
            geojson = json.load(f)

        valid_features = []
        for feat in geojson.get("features", []):
            props = feat.get("properties", {})
            raw_name = str(
                props.get("shapeName")
                or props.get("KAB_KOTA")
                or props.get("NAME_2")
                or ""
            ).upper().strip()

            std_name = kode_map.get(raw_name, raw_name)
            if not std_name.startswith(("KABUPATEN ", "KOTA ")):
                std_name = f"KABUPATEN {std_name}"

            if std_name in kode_map.values():
                feat["properties"]["nama_std"] = std_name
                valid_features.append(feat)

        if len(valid_features) >= 25:
            return {"type": "FeatureCollection", "features": valid_features}
    except Exception:
        pass

    return None

@st.cache_data
def load_jabar_stunting_data():
    df_persen = pd.read_csv("data/od_17148_persentase_balita_stunting__kabupatenkota_v3.csv")
    df_jumlah = pd.read_csv("data/jumlah_balita_stunting_berdasarkan_kabupaten_kota_di.csv")

    df = pd.merge(
        df_jumlah[["kode_kabupaten_kota", "nama_kabupaten_kota", "tahun", "jumlah_balita_stunting"]],
        df_persen[["kode_kabupaten_kota", "tahun", "persentase_balita_stunting"]],
        on=["kode_kabupaten_kota", "tahun"],
        how="outer"
    )

    # Batasi dataset secara ketat pada rentang tahun 2014–2024
    df = df[(df["tahun"] >= 2014) & (df["tahun"] <= 2024)].copy()

    df["tipe_wilayah"] = np.where(df["nama_kabupaten_kota"].str.startswith("KOTA"), "Kota", "Kabupaten")
    df["nama_ringkas"] = (
        df["nama_kabupaten_kota"]
        .str.replace("KABUPATEN ", "Kab. ", regex=False)
        .str.replace("KOTA ", "Kota ", regex=False)
    )
    coords = {
        3201: (-6.4797, 106.8249), 3202: (-6.9881, 106.5501), 3203: (-6.8225, 107.1425),
        3204: (-7.0253, 107.5197), 3205: (-7.2279, 107.9087), 3206: (-7.3511, 108.2173),
        3207: (-7.3257, 108.3514), 3208: (-6.9765, 108.4841), 3209: (-6.7648, 108.4789),
        3210: (-6.8364, 108.2279), 3211: (-6.8583, 107.9206), 3212: (-6.3264, 108.3200),
        3213: (-6.5714, 107.7587), 3214: (-6.5569, 107.4433), 3215: (-6.3227, 107.3376),
        3216: (-6.2651, 107.1265), 3217: (-6.8452, 107.4478), 3218: (-7.6673, 108.6404),
        3271: (-6.5971, 106.8060), 3272: (-6.9277, 106.9300), 3273: (-6.9175, 107.6191),
        3274: (-6.7320, 108.5523), 3275: (-6.2383, 106.9756), 3276: (-6.4025, 106.7942),
        3277: (-6.8722, 107.5425), 3278: (-7.3274, 108.2207), 3279: (-7.3699, 108.5321)
    }
    df["lat"] = df["kode_kabupaten_kota"].map(lambda x: coords.get(x, (-6.9, 107.6))[0])
    df["lon"] = df["kode_kabupaten_kota"].map(lambda x: coords.get(x, (-6.9, 107.6))[1])
    return df

df = load_jabar_stunting_data()
jabar_geojson = load_jabar_geojson()

# 3. Sidebar: Pengaturan Tampilan & Kontrol Filter Interaktif (2014–2024)
st.sidebar.markdown(
    "<h3 style='font-family:\"Plus Jakarta Sans\", sans-serif; font-size:19px; "
    "font-weight:800; line-height:1.35; margin-top:0; margin-bottom:8px;'>"
    "🎛️ Panel Kontrol & Filter Interaktif</h3>",
    unsafe_allow_html=True
)
dark_mode = st.sidebar.toggle("🌙 Mode Gelap (Dark Mode)", value=False)
st.sidebar.markdown("---")

# Filter 1: Tahun Fokus (2014–2024)
daftar_tahun = sorted(df["tahun"].unique(), reverse=True)
filter_tahun = st.sidebar.selectbox(
    "Filter Tahun:",
    options=daftar_tahun,
    index=0  # Default 2024
)

# Filter 2: Rentang Tahun Tren (2014–2024)
daftar_tahun_asc = sorted(df["tahun"].unique())
rentang_tren = st.sidebar.select_slider(
    "Rentang Tahun Tren Multi-Tahun:",
    options=daftar_tahun_asc,
    value=(2014, 2024)
)

# Filter 3: Kategori Wilayah (Kabupaten vs Kota)
filter_tipe = st.sidebar.radio(
    "Filter Kategori Wilayah:",
    options=["Semua", "Kabupaten", "Kota"],
    horizontal=True
)

# Filter 4: Kabupaten / Kota Spesifik
if filter_tipe == "Semua":
    opsi_wilayah = sorted(df["nama_kabupaten_kota"].unique().tolist())
else:
    opsi_wilayah = sorted(df[df["tipe_wilayah"] == filter_tipe]["nama_kabupaten_kota"].unique().tolist())

daftar_wilayah = ["Semua Kabupaten/Kota"] + opsi_wilayah
filter_wilayah = st.sidebar.selectbox(
    "Filter Kabupaten / Kota:",
    options=daftar_wilayah,
    index=0
)

st.sidebar.markdown("---")
st.sidebar.info(
    "**Sumber Data:**\nOpen Data Provinsi Jawa Barat\n\n"
    "**Cakupan Wilayah:**\n18 Kabupaten & 9 Kota (27 Wilayah)\n\n"
    "**Periode Data:**\nTahun 2014 – 2024"
)

# 4. Palet Dinamis Adaptif (Light Mode vs Dark Mode WCAG AA)
if dark_mode:
    UI_THEME = {
        "canvas": "#0B1120",
        "card": "#1E293B",
        "sidebar": "#111827",
        "hero_bg": "linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%)",
        "hero_border": "#38BDF8",
        "badge_bg": "rgba(56, 189, 248, 0.18)",
        "badge_text": "#7DD3FC",
        "title": "#F8FAFC",
        "text": "#F1F5F9",
        "muted": "#CBD5E1",
        "border": "#334155",
        "grid": "#334155",
        "accent_top": "#38BDF8",
        "bar_kab": "#38BDF8",
        "bar_kota": "#2DD4BF",
        "map_land": "#1E293B",
        "map_ocean": "#0F172A",
        "map_line": "#1E293B",
        "heat_low": "#1E293B",
        "filter_bg": "#1E293B",
        "filter_hover": "#27354F",
        "filter_border": "#475569",
        "filter_focus": "#38BDF8"
    }
else:
    UI_THEME = {
        "canvas": "#F4F7FB",
        "card": EXEC_PALETTE["white"],
        "sidebar": EXEC_PALETTE["white"],
        "hero_bg": "linear-gradient(135deg, #0F294A 0%, #1E4976 60%, #0D9488 100%)",
        "hero_border": "#0D9488",
        "badge_bg": "rgba(255, 255, 255, 0.16)",
        "badge_text": "#FFFFFF",
        "title": EXEC_PALETTE["navy"],
        "text": EXEC_PALETTE["text_dark"],
        "muted": EXEC_PALETTE["text_muted"],
        "border": "#E2E8F0",
        "grid": "#E2E8F0",
        "accent_top": EXEC_PALETTE["navy"],
        "bar_kab": EXEC_PALETTE["navy"],
        "bar_kota": EXEC_PALETTE["teal"],
        "map_land": "#EDF2F7",
        "map_ocean": "#E2E8F0",
        "map_line": "#FFFFFF",
        "heat_low": "#F8FAFC",
        "filter_bg": "#F8FAFC",
        "filter_hover": "#E2E8F0",
        "filter_border": "#CBD5E1",
        "filter_focus": EXEC_PALETTE["navy"]
    }

def style_fig(fig):
    """Menyelaraskan tampilan grafik Plotly & mencegah label sumbu bertumpuk."""
    fig.update_layout(
        paper_bgcolor=UI_THEME["card"],
        plot_bgcolor=UI_THEME["card"],
        font=dict(color=UI_THEME["text"], family="'DM Sans', sans-serif"),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#38BDF8",
            font=dict(color="#F8FAFC", family="'DM Sans', sans-serif", size=12)
        ),
        xaxis=dict(
            automargin=True,
            title_standoff=12,
            gridcolor=UI_THEME["grid"],
            tickfont=dict(color=UI_THEME["muted"]),
            title_font=dict(color=UI_THEME["muted"])
        ),
        yaxis=dict(
            automargin=True,
            title_standoff=15,
            gridcolor=UI_THEME["grid"],
            tickfont=dict(color=UI_THEME["muted"]),
            title_font=dict(color=UI_THEME["muted"])
        ),
        legend=dict(font=dict(color=UI_THEME["text"]))
    )
    return fig

def render_chart_header(chart_title, subtitle_tag, pengaruh_filter, deskripsi_chart, judul_popover=None):
    """Header kartu chart yang kaya dengan sub-tag analitik & tombol popover info '!'."""
    judul_info = judul_popover or chart_title
    col_title, col_icon = st.columns([0.91, 0.09], vertical_alignment="center")
    with col_title:
        st.markdown(
            f"<div style='font-family:\"Plus Jakarta Sans\", sans-serif; font-size:16px; "
            f"font-weight:700; color:{UI_THEME['title']}; line-height:1.3;'>"
            f"{chart_title}</div>"
            f"<div style='font-size:12px; color:{UI_THEME['muted']}; margin-top:2px;'>{subtitle_tag}</div>",
            unsafe_allow_html=True
        )
    with col_icon:
        with st.popover("!", help="Klik untuk melihat pengaruh filter & penjelasan grafik"):
            st.markdown(
                f"<div style='font-family:\"Plus Jakarta Sans\", sans-serif; font-size:15px; "
                f"font-weight:700; color:{UI_THEME['title']}; margin-bottom:8px; "
                f"border-bottom:1px solid {UI_THEME['border']}; padding-bottom:6px;'>"
                f"ℹ️ {judul_info}</div>",
                unsafe_allow_html=True
            )
            st.markdown(f"**🎛️ Pengaruh Filter:**\n{pengaruh_filter}")
            st.markdown(f"**📊 Apa yang Ditampilkan Grafik Ini:**\n{deskripsi_chart}")

# Inject CSS Adaptif & Kartu Visual
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'DM Sans', sans-serif;
    color: {UI_THEME['text']};
}}

.stApp {{
    background-color: {UI_THEME['canvas']};
}}

header[data-testid="stHeader"] {{
    background-color: {UI_THEME['canvas']};
}}

h1, h2, h3, h4 {{
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: {UI_THEME['title']} !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em;
}}

p, span, label, small, .stCaption, [data-testid="stCaptionContainer"] {{
    color: {UI_THEME['text']} !important;
}}

[data-testid="stCaptionContainer"] p {{
    color: {UI_THEME['muted']} !important;
}}

/* Hero Banner Atas */
.hero-banner {{
    background: {UI_THEME['hero_bg']};
    border-radius: 16px;
    padding: 24px 30px;
    margin-bottom: 20px;
    border: 1px solid {UI_THEME['hero_border']};
    box-shadow: 0 10px 25px -5px rgba(15, 41, 74, 0.22);
}}

.hero-course-badge {{
    display: inline-block;
    background: {UI_THEME['badge_bg']};
    color: {UI_THEME['badge_text']} !important;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 6px 14px;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.30);
    margin-bottom: 10px;
}}

.hero-main-title {{
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 28px;
    font-weight: 800;
    color: #FFFFFF !important;
    line-height: 1.25;
    margin: 0 0 8px 0;
}}

.hero-subtitle {{
    font-size: 14px;
    color: #E2E8F0 !important;
    margin: 0 0 14px 0;
}}

.hero-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}}

.hero-pill {{
    background: rgba(15, 23, 42, 0.35);
    color: #F8FAFC !important;
    font-size: 12px;
    font-weight: 600;
    padding: 4px 12px;
    border-radius: 8px;
    border: 1px solid rgba(255, 255, 255, 0.18);
}}

/* Kartu Container Grafik */
div[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: {UI_THEME['card']};
    border: 1px solid {UI_THEME['border']} !important;
    border-radius: 14px !important;
    padding: 16px 18px !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
}}

/* KPI Metric Cards */
div[data-testid="stMetric"] {{
    background-color: {UI_THEME['card']};
    border-top: 4px solid {UI_THEME['accent_top']};
    border-left: 1px solid {UI_THEME['border']};
    border-right: 1px solid {UI_THEME['border']};
    border-bottom: 1px solid {UI_THEME['border']};
    padding: 16px 20px;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
}}

div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] p {{
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: {UI_THEME['muted']} !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}}

div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] div {{
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: {UI_THEME['title']} !important;
    font-weight: 800 !important;
    font-size: 1.55rem !important;
}}

section[data-testid="stSidebar"] {{
    background-color: {UI_THEME['sidebar']};
    border-right: 1px solid {UI_THEME['border']};
}}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] label p,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2 {{
    color: {UI_THEME['title']} !important;
    font-weight: 600 !important;
}}

section[data-testid="stSidebar"] h3 {{
    color: {UI_THEME['title']} !important;
    font-weight: 800 !important;
}}

div[data-baseweb="select"] > div {{
    background-color: {UI_THEME['filter_bg']} !important;
    color: {UI_THEME['title']} !important;
    border: 1.5px solid {UI_THEME['filter_border']} !important;
    border-radius: 10px !important;
    transition: all 0.2s ease;
}}

div[data-baseweb="select"] > div:hover {{
    background-color: {UI_THEME['filter_hover']} !important;
    border-color: {UI_THEME['filter_focus']} !important;
}}

div[data-baseweb="select"] span,
div[data-baseweb="select"] div[value],
div[data-baseweb="select"] input {{
    color: {UI_THEME['title']} !important;
    -webkit-text-fill-color: {UI_THEME['title']} !important;
    font-weight: 500 !important;
}}

div[data-baseweb="select"] svg {{
    fill: {UI_THEME['title']} !important;
    color: {UI_THEME['title']} !important;
}}

/* Tombol Popover '!' di samping judul chart */
div[data-testid="stPopover"] {{
    display: flex;
    justify-content: flex-end;
}}

div[data-testid="stPopover"] > button {{
    background-color: {UI_THEME['card']} !important;
    color: {UI_THEME['accent_top']} !important;
    border: 1.5px solid {UI_THEME['accent_top']} !important;
    border-radius: 50% !important;
    width: 28px !important;
    height: 28px !important;
    min-height: 28px !important;
    padding: 0 !important;
    font-weight: 800 !important;
    font-size: 13px !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
    transition: transform 0.15s ease, background-color 0.2s ease;
}}

div[data-testid="stPopover"] > button:hover {{
    background-color: {UI_THEME['accent_top']} !important;
    color: {UI_THEME['canvas']} !important;
    transform: scale(1.1);
}}

div[data-testid="stPopover"] > button p {{
    color: inherit !important;
    font-weight: 800 !important;
    margin: 0 !important;
}}

div[data-testid="stPopoverBody"] {{
    background-color: {UI_THEME['card']} !important;
    border: 1.5px solid {UI_THEME['filter_border']} !important;
    border-radius: 12px !important;
    padding: 16px !important;
    max-width: 400px !important;
}}

ul[data-baseweb="menu"],
div[data-baseweb="popover"] > div {{
    background-color: {UI_THEME['card']} !important;
    border: 1px solid {UI_THEME['filter_border']} !important;
    border-radius: 10px !important;
}}

ul[data-baseweb="menu"] li,
ul[data-baseweb="menu"] li span {{
    background-color: transparent !important;
    color: {UI_THEME['text']} !important;
}}

ul[data-baseweb="menu"] li:hover,
ul[data-baseweb="menu"] li[aria-selected="true"] {{
    background-color: {UI_THEME['filter_hover']} !important;
    color: {UI_THEME['title']} !important;
}}
</style>
""", unsafe_allow_html=True)

# 5. Header Banner (Judul Tugas UAS Visualisasi Data + Judul Dashboard)
label_wilayah_aktif = (
    filter_wilayah.replace("KABUPATEN ", "Kab. ").replace("KOTA ", "Kota ")
    if filter_wilayah != "Semua Kabupaten/Kota" else "Semua Kabupaten/Kota (27)"
)

st.markdown(f"""
<div class="hero-banner">
    <div class="hero-course-badge">🎓 TUGAS UAS VISUALISASI DATA</div>
    <div class="hero-main-title">🏥 Dashboard Analitik Balita Stunting Provinsi Jawa Barat</div>
    <div class="hero-subtitle">
        Pemantauan Sebaran Spasial, Korelasi Prevalensi, dan Dinamika Tren Multi-Tahun (2014–2024) • Sumber: <b>Open Data Jawa Barat</b>
    </div>
    <div class="hero-pills">
        <span class="hero-pill">📅 Tahun Fokus: {filter_tahun}</span>
        <span class="hero-pill">📈 Rentang Tren: {rentang_tren[0]}–{rentang_tren[1]}</span>
        <span class="hero-pill">🏛️ Kategori: {filter_tipe}</span>
        <span class="hero-pill">📍 Wilayah: {label_wilayah_aktif}</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Penerapan Filter Data (2014–2024)
df_year = df[df["tahun"] == filter_tahun].copy()
df_trend = df[(df["tahun"] >= rentang_tren[0]) & (df["tahun"] <= rentang_tren[1])].copy()

if filter_tipe != "Semua":
    df_year = df_year[df_year["tipe_wilayah"] == filter_tipe]
    df_trend = df_trend[df_trend["tipe_wilayah"] == filter_tipe]

if filter_wilayah != "Semua Kabupaten/Kota":
    df_year = df_year[df_year["nama_kabupaten_kota"] == filter_wilayah]
    df_trend = df_trend[df_trend["nama_kabupaten_kota"] == filter_wilayah]

# 6. KPI Cards dengan Perbandingan Tahun Sebelumnya (YoY)
c1, c2, c3, c4 = st.columns(4)
total_stunting = int(df_year["jumlah_balita_stunting"].sum())
avg_persen = df_year["persentase_balita_stunting"].mean()

idx_max_jml = df_year["jumlah_balita_stunting"].idxmax()
top_jumlah_wilayah = df_year.loc[idx_max_jml, "nama_ringkas"]
top_jumlah_val = int(df_year.loc[idx_max_jml, "jumlah_balita_stunting"])

idx_max_pct = df_year["persentase_balita_stunting"].idxmax()
top_persen_wilayah = df_year.loc[idx_max_pct, "nama_ringkas"]
top_persen_val = df_year.loc[idx_max_pct, "persentase_balita_stunting"]

if filter_tahun > 2014:
    df_prev_kpi = df[df["tahun"] == (filter_tahun - 1)].copy()
    if filter_tipe != "Semua":
        df_prev_kpi = df_prev_kpi[df_prev_kpi["tipe_wilayah"] == filter_tipe]
    if filter_wilayah != "Semua Kabupaten/Kota":
        df_prev_kpi = df_prev_kpi[df_prev_kpi["nama_kabupaten_kota"] == filter_wilayah]

    prev_total = int(df_prev_kpi["jumlah_balita_stunting"].sum())
    prev_avg_pct = df_prev_kpi["persentase_balita_stunting"].mean()
    delta_total = total_stunting - prev_total
    delta_pct = avg_persen - prev_avg_pct

    c1.metric(
        "Total Balita Stunting",
        f"{total_stunting:,} Orang",
        delta=f"{delta_total:+,} vs {filter_tahun - 1}",
        delta_color="inverse"
    )
    c2.metric(
        "Rata-Rata Prevalensi",
        f"{avg_persen:.2f}%",
        delta=f"{delta_pct:+.2f}% vs {filter_tahun - 1}",
        delta_color="inverse"
    )
else:
    c1.metric("Total Balita Stunting", f"{total_stunting:,} Orang", delta="Tahun Dasar 2014", delta_color="off")
    c2.metric("Rata-Rata Prevalensi", f"{avg_persen:.2f}%", delta="Tahun Dasar 2014", delta_color="off")

c3.metric("Beban Kasus Tertinggi", top_jumlah_wilayah, delta=f"{top_jumlah_val:,} Orang", delta_color="off")
c4.metric("Prevalensi Tertinggi", top_persen_wilayah, delta=f"{top_persen_val:.2f}%", delta_color="off")

st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

# 7. Baris 1: Visualisasi 1 (Peta Spasial) & Visualisasi 2 (Bar Chart Top 10 + Garis Rata-Rata)
r1_c1, r1_c2 = st.columns([1.15, 1])

with r1_c1:
    with st.container(border=True):
        render_chart_header(
            chart_title=f"Sebaran Jumlah Stunting di Jawa Barat ({filter_tahun})",
            subtitle_tag="Peta Koroplet Geografis • Satuan: Jumlah Balita (Orang)",
            pengaruh_filter="Dinamis mengikuti **Filter Tahun**, **Filter Kategori Wilayah**, dan **Filter Kabupaten / Kota** (tidak terpengaruh **Rentang Tahun Tren Multi-Tahun**).",
            deskripsi_chart="Menampilkan peta sebaran geografis **jumlah absolut balita stunting (orang)** di 27 Kabupaten/Kota Jawa Barat menggunakan gradasi warna dari **Teal** (rendah), **Gold** (menengah), hingga **Coral** (tinggi). Gunakan *scroll wheel* mouse untuk memperbesar (*zoom*) dan geser (*pan*) area peta."
        )
        color_col = "jumlah_balita_stunting"
        color_label = "Jumlah (Orang)"

        if jabar_geojson is not None:
            fig_map = px.choropleth_map(
                df_year,
                geojson=jabar_geojson,
                locations="nama_kabupaten_kota",
                featureidkey="properties.nama_std",
                color=color_col,
                hover_name="nama_ringkas",
                hover_data={
                    "nama_kabupaten_kota": False,
                    "jumlah_balita_stunting": ":,"
                },
                color_continuous_scale=[EXEC_PALETTE["teal"], EXEC_PALETTE["gold"], EXEC_PALETTE["coral"]],
                labels={
                    "jumlah_balita_stunting": "Jumlah Balita Stunting (Orang)"
                },
                map_style="white-bg",
                center={"lat": -6.92, "lon": 107.60},
                zoom=6.6,
                opacity=0.92
            )
            fig_map.update_traces(marker_line_width=1.2, marker_line_color=UI_THEME["map_line"])

            # Lapisan latar siluet seluruh 27 wilayah Jabar agar wilayah terfilter tidak terlihat melayang
            all_jabar_locs = [feat["properties"]["nama_std"] for feat in jabar_geojson["features"]]
            base_map = px.choropleth_map(
                geojson=jabar_geojson,
                locations=all_jabar_locs,
                featureidkey="properties.nama_std",
                color_discrete_sequence=[UI_THEME["map_land"]],
                map_style="white-bg",
                opacity=0.55
            )
            base_map.update_traces(
                marker_line_width=0.8,
                marker_line_color=UI_THEME["border"],
                hoverinfo="skip",
                showlegend=False
            )
            fig_map.add_trace(base_map.data[0])
            fig_map.data = (fig_map.data[1], fig_map.data[0])
        else:
            fig_map = px.scatter_geo(
                df_year,
                lat="lat",
                lon="lon",
                size="jumlah_balita_stunting",
                color=color_col,
                hover_name="nama_ringkas",
                hover_data={"jumlah_balita_stunting": ":,", "lat": False, "lon": False},
                color_continuous_scale=[EXEC_PALETTE["teal"], EXEC_PALETTE["gold"], EXEC_PALETTE["coral"]],
                size_max=28,
                labels={"jumlah_balita_stunting": "Jumlah Balita Stunting (Orang)"}
            )
            fig_map.update_geos(
                center=dict(lat=-6.95, lon=107.60),
                lataxis_range=[-7.85, -5.90],
                lonaxis_range=[106.35, 108.85],
                showland=True, landcolor=UI_THEME["map_land"],
                showocean=True, oceancolor=UI_THEME["map_ocean"],
                showcoastlines=True, coastlinecolor="#94A3B8",
                resolution=50
            )

        fig_map.update_layout(
            height=420,
            margin=dict(l=10, r=10, t=12, b=12),
            map=dict(
                style="white-bg",
                center={"lat": -6.92, "lon": 107.60},
                zoom=6.6
            ),
            coloraxis_colorbar=dict(
                title=dict(text=color_label, font=dict(color=UI_THEME["text"])),
                tickfont=dict(color=UI_THEME["muted"]),
                thickness=14,
                len=0.75
            )
        )
        st.plotly_chart(style_fig(fig_map), use_container_width=True, theme=None, config={"scrollZoom": True})
        st.caption("**Temuan Utama:** Wilayah Kabupaten dengan populasi besar di Jawa Barat bagian selatan dan tengah memiliki konsentrasi jumlah balita stunting tertinggi.")

with r1_c2:
    with st.container(border=True):
        render_chart_header(
            chart_title=f"10 Wilayah Kasus Stunting Tertinggi ({filter_tahun})",
            subtitle_tag="Peringkat Beban Kasus Absolut • Kabupaten vs Kota",
            pengaruh_filter="Dinamis mengikuti **Filter Tahun**, **Filter Kategori Wilayah**, dan **Filter Kabupaten / Kota** (tidak terpengaruh **Rentang Tahun Tren Multi-Tahun**).",
            deskripsi_chart="Menampilkan peringkat 10 wilayah dengan jumlah absolut balita stunting terbanyak (satuan orang) dari tertinggi ke terendah, dilengkapi garis putus-putus rata-rata wilayah terfilter."
        )
        top10 = df_year.sort_values("jumlah_balita_stunting", ascending=False).head(10).iloc[::-1]
        mean_kasus = df_year["jumlah_balita_stunting"].mean()

        fig_bar = px.bar(
            top10,
            x="jumlah_balita_stunting",
            y="nama_ringkas",
            orientation="h",
            color="tipe_wilayah",
            text="jumlah_balita_stunting",
            color_discrete_map={"Kabupaten": UI_THEME["bar_kab"], "Kota": UI_THEME["bar_kota"]},
            labels={
                "jumlah_balita_stunting": "Jumlah Balita Stunting (Orang)",
                "nama_ringkas": "",
                "tipe_wilayah": ""
            }
        )
        fig_bar.update_traces(
            texttemplate="%{text:,}",
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=UI_THEME["text"], size=11)
        )
        if len(df_year) > 1:
            fig_bar.add_vline(
                x=mean_kasus,
                line_dash="dash",
                line_width=1.5,
                line_color=EXEC_PALETTE["coral"],
                annotation_text=f"Rata-rata: {mean_kasus:,.0f}",
                annotation_position="top right",
                annotation_font=dict(color=EXEC_PALETTE["coral"], size=11)
            )
        fig_bar.update_layout(
            height=420,
            margin=dict(l=10, r=55, t=22, b=60),
            yaxis=dict(automargin=True, categoryorder="total ascending", tickfont=dict(size=11)),
            xaxis=dict(range=[0, top10["jumlah_balita_stunting"].max() * 1.24]),
            legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5, title_text="")
        )
        st.plotly_chart(style_fig(fig_bar), use_container_width=True, theme=None)
        st.caption("**Temuan Utama:** Wilayah Kabupaten berpopulasi besar mendominasi 10 besar dan berada jauh di atas garis rata-rata provinsi.")

st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

# 8. Baris 2: Visualisasi 3 (Line Chart Tren 2014–2024) & Visualisasi 4 (Scatter Plot 4-Kuadran)
r2_c1, r2_c2 = st.columns(2)

with r2_c1:
    with st.container(border=True):
        render_chart_header(
            chart_title=f"Tren Jumlah Balita Stunting ({rentang_tren[0]}–{rentang_tren[1]})",
            subtitle_tag="Analisis Deret Waktu (Time-Series) • Kabupaten vs Kota",
            pengaruh_filter="Mengikuti **Rentang Tahun Tren Multi-Tahun**, **Filter Kategori Wilayah**, dan **Filter Kabupaten / Kota** (tidak terpengaruh **Filter Tahun** tunggal).",
            deskripsi_chart="Menampilkan grafik garis deret waktu (*time-series*) yang melacak perubahan akumulasi jumlah balita stunting secara terpisah antara kelompok **Kabupaten** dan **Kota**."
        )
        tren_tipe = df_trend.groupby(["tahun", "tipe_wilayah"])["jumlah_balita_stunting"].sum().reset_index()
        fig_line = px.line(
            tren_tipe,
            x="tahun",
            y="jumlah_balita_stunting",
            color="tipe_wilayah",
            markers=True,
            color_discrete_map={"Kabupaten": UI_THEME["bar_kab"], "Kota": UI_THEME["bar_kota"]},
            labels={
                "tahun": "Tahun",
                "jumlah_balita_stunting": "Total Balita Stunting (Orang)",
                "tipe_wilayah": ""
            }
        )
        fig_line.update_traces(line=dict(width=3), marker=dict(size=8))
        fig_line.update_xaxes(dtick=1, tickangle=-30)
        fig_line.update_layout(
            height=400,
            margin=dict(l=75, r=20, t=15, b=65),
            yaxis=dict(automargin=True, title_standoff=15),
            legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5, title_text="")
        )
        st.plotly_chart(style_fig(fig_line), use_container_width=True, theme=None)
        st.caption("**Temuan Utama:** Tren penurunan jangka panjang mencapai titik terendah pada 2023 sebelum mengalami kenaikan kembali pada 2024.")

with r2_c2:
    with st.container(border=True):
        render_chart_header(
            chart_title=f"Kuadran Kasus vs Prevalensi Stunting ({filter_tahun})",
            subtitle_tag="Pemetaan 4 Kuadran Prioritas Intervensi • X: Populasi Kasus | Y: Prevalensi (%)",
            pengaruh_filter="Dinamis mengikuti **Filter Tahun**, **Filter Kategori Wilayah**, dan **Filter Kabupaten / Kota** (tidak terpengaruh **Rentang Tahun Tren Multi-Tahun**).",
            deskripsi_chart="Memetakan hubungan antara **Jumlah Balita Stunting** (sumbu X) dan **Persentase Prevalensi** (sumbu Y) dengan garis rata-rata sebagai pembagi **4 kuadran prioritas**."
        )
        df_scat = df_year.dropna(subset=["persentase_balita_stunting"])
        fig_scatter = px.scatter(
            df_scat,
            x="jumlah_balita_stunting",
            y="persentase_balita_stunting",
            color="tipe_wilayah",
            size="jumlah_balita_stunting",
            hover_name="nama_ringkas",
            hover_data={
                "tipe_wilayah": False,
                "jumlah_balita_stunting": ":,",
                "persentase_balita_stunting": ":.2f"
            },
            color_discrete_map={"Kabupaten": UI_THEME["bar_kab"], "Kota": EXEC_PALETTE["gold"]},
            labels={
                "jumlah_balita_stunting": "Jumlah Balita Stunting (Orang)",
                "persentase_balita_stunting": "Prevalensi Stunting (%)",
                "tipe_wilayah": ""
            }
        )
        fig_scatter.update_traces(marker=dict(opacity=0.88, line=dict(width=1.2, color="white")))

        if len(df_scat) > 1:
            avg_x = df_scat["jumlah_balita_stunting"].mean()
            avg_y = df_scat["persentase_balita_stunting"].mean()
            fig_scatter.add_vline(x=avg_x, line_dash="dot", line_width=1.2, line_color=UI_THEME["muted"])
            fig_scatter.add_hline(
                y=avg_y,
                line_dash="dot",
                line_width=1.2,
                line_color=UI_THEME["muted"],
                annotation_text=f"Rata-rata Prevalensi: {avg_y:.1f}%",
                annotation_position="top left",
                annotation_font=dict(color=UI_THEME["muted"], size=11)
            )

        fig_scatter.update_layout(
            height=400,
            margin=dict(l=65, r=20, t=15, b=65),
            yaxis=dict(automargin=True, title_standoff=15),
            legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5, title_text="")
        )
        st.plotly_chart(style_fig(fig_scatter), use_container_width=True, theme=None)
        st.caption("**Temuan Utama:** Kuadran kanan atas menandai daerah berisiko ganda (kasus banyak & prevalensi tinggi), sementara beberapa Kota berada di kuadran kiri atas.")

st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

# 9. Baris 3: Visualisasi 5 (Annotated Heatmap Lintas Tahun 2014–2024)
with st.container(border=True):
    render_chart_header(
        chart_title=f"Matriks Prevalensi Stunting per Wilayah ({rentang_tren[0]}–{rentang_tren[1]})",
        subtitle_tag="Rapor Historis Lintas Tahun • Urutan Alfabetis Kabupaten/Kota (%)",
        pengaruh_filter="Mengikuti **Rentang Tahun Tren Multi-Tahun**, **Filter Kategori Wilayah**, dan **Filter Kabupaten / Kota** (tidak terpengaruh **Filter Tahun** tunggal).",
        deskripsi_chart="Menampilkan matriks intensitas warna lintas tahun berisi angka persentase prevalensi (%) untuk setiap Kabupaten/Kota, disusun alfabetis (A–Z) dari atas ke bawah."
    )
    pivot_heat = df_trend.pivot(
        index="nama_ringkas", columns="tahun", values="persentase_balita_stunting"
    ).sort_index(ascending=True)
    dynamic_height = max(320, len(pivot_heat) * 26 + 85)

    fig_heat = px.imshow(
        pivot_heat,
        aspect="auto",
        text_auto=".1f",
        color_continuous_scale=[UI_THEME["heat_low"], EXEC_PALETTE["teal"], EXEC_PALETTE["gold"], EXEC_PALETTE["coral"]],
        labels={"x": "Tahun", "y": "Wilayah", "color": "Prevalensi (%)"}
    )
    fig_heat.update_traces(textfont=dict(size=10))
    fig_heat.update_yaxes(title_text="")
    fig_heat.update_layout(
        height=dynamic_height,
        margin=dict(l=10, r=20, t=15, b=35),
        yaxis=dict(automargin=True, dtick=1, tickfont=dict(size=11)),
        xaxis=dict(dtick=1, tickfont=dict(size=11)),
        coloraxis_colorbar=dict(
            title=dict(text="Prevalensi (%)", font=dict(color=UI_THEME["text"])),
            tickfont=dict(color=UI_THEME["muted"])
        )
    )
    st.plotly_chart(style_fig(fig_heat), use_container_width=True, theme=None)
    st.caption("**Temuan Utama:** Pergeseran warna secara horizontal dari Coral/Gold pada periode awal menjadi dominan Teal setelah 2021 menunjukkan penurunan prevalensi yang merata.")

st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

# 10. Baris 4: Visualisasi 6 (Box Plot Distribusi) & Visualisasi 7 (Diverging Bar Chart Perubahan YoY Tanpa Label Angka)
r3_c1, r3_c2 = st.columns(2)

with r3_c1:
    with st.container(border=True):
        render_chart_header(
            chart_title=f"Sebaran & Disparitas Prevalensi Tahunan ({rentang_tren[0]}–{rentang_tren[1]})",
            subtitle_tag="Distribusi Statistik Antar-Wilayah • Median, Kuartil & Outlier",
            pengaruh_filter="Mengikuti **Rentang Tahun Tren Multi-Tahun**, **Filter Kategori Wilayah**, dan **Filter Kabupaten / Kota** (tidak terpengaruh **Filter Tahun** tunggal).",
            deskripsi_chart="Menampilkan ringkasan sebaran statistik prevalensi antar-wilayah tiap tahun berupa nilai median (garis tengah kotak), rentang antarkuartil 25%–75% (badan kotak), serta titik distribusi individual setiap daerah."
        )
        df_box = df_trend.dropna(subset=["persentase_balita_stunting"])
        fig_box = px.box(
            df_box,
            x="tahun",
            y="persentase_balita_stunting",
            points="all",
            hover_name="nama_ringkas",
            color_discrete_sequence=[UI_THEME["bar_kab"]],
            labels={
                "tahun": "Tahun",
                "persentase_balita_stunting": "Prevalensi Stunting (%)"
            }
        )
        fig_box.update_traces(marker=dict(size=5, opacity=0.65, color=UI_THEME["bar_kota"]))
        fig_box.update_xaxes(dtick=1, tickangle=-30)
        fig_box.update_layout(
            height=400,
            margin=dict(l=65, r=20, t=15, b=55),
            yaxis=dict(automargin=True, title_standoff=15)
        )
        st.plotly_chart(style_fig(fig_box), use_container_width=True, theme=None)
        st.caption("**Temuan Utama:** Penyempitan tinggi kotak dari tahun ke tahun menandakan kesenjangan prevalensi antar-daerah semakin berkurang.")

with r3_c2:
    with st.container(border=True):
        render_chart_header(
            chart_title=f"Perubahan Kasus Stunting ({filter_tahun - 1} → {filter_tahun})" if filter_tahun > 2014 else "Perubahan Kasus Stunting Tahunan",
            subtitle_tag="Analisis Dinamika Year-over-Year (YoY) • Selisih Orang",
            pengaruh_filter="Dinamis mengikuti **Filter Tahun** (selisih terhadap `Tahun - 1`), **Filter Kategori Wilayah**, dan **Filter Kabupaten / Kota** (tidak terpengaruh **Rentang Tahun Tren Multi-Tahun**).",
            deskripsi_chart="Menampilkan grafik batang dua arah (*diverging bar*) yang mengukur selisih perubahan jumlah balita stunting dibandingkan satu tahun sebelumnya, dengan garis vertikal `0` sebagai pemisah kenaikan (kanan) dan penurunan (kiri)."
        )
        if filter_tahun > 2014:
            df_prev = df[df["tahun"] == (filter_tahun - 1)][["kode_kabupaten_kota", "jumlah_balita_stunting"]].rename(
                columns={"jumlah_balita_stunting": "jumlah_lalu"}
            )
            df_delta = pd.merge(df_year, df_prev, on="kode_kabupaten_kota")
            df_delta["selisih_kasus"] = df_delta["jumlah_balita_stunting"] - df_delta["jumlah_lalu"]
            df_delta["status_tren"] = np.where(df_delta["selisih_kasus"] > 0, "Meningkat", "Menurun / Tetap")

            df_delta["abs_selisih"] = df_delta["selisih_kasus"].abs()
            top_delta = df_delta.sort_values("abs_selisih", ascending=False).head(12)

            fig_div = px.bar(
                top_delta,
                x="selisih_kasus",
                y="nama_ringkas",
                orientation="h",
                color="status_tren",
                hover_name="nama_ringkas",
                hover_data={
                    "nama_ringkas": False,
                    "status_tren": False,
                    "jumlah_lalu": ":,",
                    "jumlah_balita_stunting": ":,",
                    "selisih_kasus": ":+,"
                },
                color_discrete_map={
                    "Meningkat": EXEC_PALETTE["coral"],
                    "Menurun / Tetap": UI_THEME["bar_kota"]
                },
                labels={
                    "selisih_kasus": "Selisih Kasus (Orang)",
                    "jumlah_lalu": f"Jumlah {filter_tahun - 1} (Orang)",
                    "jumlah_balita_stunting": f"Jumlah {filter_tahun} (Orang)",
                    "nama_ringkas": "",
                    "status_tren": ""
                }
            )
            max_abs = max(top_delta["abs_selisih"].max(), 1)
            fig_div.add_vline(x=0, line_width=1.2, line_color=UI_THEME["title"])
            fig_div.update_layout(
                height=400,
                margin=dict(l=10, r=20, t=15, b=65),
                xaxis=dict(range=[-max_abs * 1.12, max_abs * 1.12]),
                yaxis=dict(automargin=True, categoryorder="total ascending", tickfont=dict(size=11)),
                legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5, title_text="")
            )
            st.plotly_chart(style_fig(fig_div), use_container_width=True, theme=None)
            st.caption(f"**Temuan Utama:** Batang Coral menunjukkan lonjakan kasus dibanding {filter_tahun - 1}, sedangkan Teal menunjukkan keberhasilan penurunan.")
        else:
            st.info("Pilih tahun **2015 ke atas** pada **Filter Tahun** untuk melihat perbandingan perubahan kasus tahunan (YoY).")

st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

# 11. Panel Ringkasan Eksekutif & Eksplorasi Data Mentah (2014–2024)
with st.container(border=True):
    tab_insight, tab_data = st.tabs(["📌 Ringkasan Insight Otomatis", "📂 Tabel Data Gabungan & Unduh CSV"])

    with tab_insight:
        col_i1, col_i2 = st.columns(2)
        with col_i1:
            st.markdown(f"""
            **1. Profil Spasial & Beban Kasus ({filter_tahun})**
            * Total balita stunting pada cakupan filter saat ini mencapai **{total_stunting:,} orang** dengan rata-rata prevalensi **{avg_persen:.2f}%**.
            * Beban kasus absolut tertinggi berada di **{top_jumlah_wilayah}** ({top_jumlah_val:,} orang), sedangkan rasio prevalensi tertinggi tercatat di **{top_persen_wilayah}** ({top_persen_val:.2f}%).
            """)
        with col_i2:
            st.markdown(f"""
            **2. Dinamika Historis ({rentang_tren[0]}–{rentang_tren[1]})**
            * Secara umum, tingkat prevalensi stunting di Jawa Barat mengalami tren penurunan konsisten sejak 2014 hingga 2023 seiring penyempitan disparitas antar-daerah.
            * Pada tahun 2024 terjadi kenaikan kembali (*rebound*) jumlah kasus di sejumlah kabupaten berpopulasi besar sehingga memerlukan intervensi terfokus.
            """)

    with tab_data:
        df_export = df_year.drop(columns=["nama_ringkas", "lat", "lon"]).rename(columns={
            "kode_kabupaten_kota": "Kode Wilayah",
            "nama_kabupaten_kota": "Kabupaten/Kota",
            "tipe_wilayah": "Kategori",
            "tahun": "Tahun",
            "jumlah_balita_stunting": "Jumlah Stunting (Orang)",
            "persentase_balita_stunting": "Prevalensi (%)"
        })
        st.dataframe(df_export, use_container_width=True, hide_index=True)
        csv_data = df_export.to_csv(index=False).encode("utf-8")
        st.download_button(
            label=f"⬇️ Unduh Data Terfilter Tahun {filter_tahun} (.CSV)",
            data=csv_data,
            file_name=f"stunting_jabar_{filter_tahun}.csv",
            mime="text/csv"
        )