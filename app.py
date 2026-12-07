import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import json
from theme.health_theme import register_health_theme, EXEC_PALETTE

# 1. Konfigurasi Halaman & Tema Kustom (Spesifikasi 3.1)
st.set_page_config(
    page_title="Dashboard Stunting Jawa Barat (2014–2025)",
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

# 3. Sidebar: Pengaturan Tampilan & Minimal 3 Kontrol Filter Data
st.sidebar.header("🎨 Tampilan & Filter Data")
dark_mode = st.sidebar.toggle("🌙 Mode Gelap (Dark Mode)", value=False)

# Filter 1: Tahun
daftar_tahun = sorted(df["tahun"].unique(), reverse=True)
filter_tahun = st.sidebar.selectbox(
    "1. Filter Tahun:",
    options=daftar_tahun,
    index=1  # Default 2024
)

# Filter 2: Kategori Wilayah (Kabupaten vs Kota)
filter_tipe = st.sidebar.radio(
    "2. Filter Kategori Wilayah:",
    options=["Semua", "Kabupaten", "Kota"],
    horizontal=True
)

# Filter 3: Kabupaten / Kota Spesifik
if filter_tipe == "Semua":
    opsi_wilayah = sorted(df["nama_kabupaten_kota"].unique().tolist())
else:
    opsi_wilayah = sorted(df[df["tipe_wilayah"] == filter_tipe]["nama_kabupaten_kota"].unique().tolist())

daftar_wilayah = ["Semua Kabupaten/Kota"] + opsi_wilayah
filter_wilayah = st.sidebar.selectbox(
    "3. Filter Kabupaten / Kota:",
    options=daftar_wilayah,
    index=0
)

# 4. Palet Dinamis Adaptif (Light Mode vs Dark Mode WCAG AA)
if dark_mode:
    UI_THEME = {
        "canvas": "#0F172A",
        "card": "#1E293B",
        "sidebar": "#1E293B",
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
        "filter_bg": "#0F172A",
        "filter_hover": "#27354F",
        "filter_border": "#475569",
        "filter_focus": "#38BDF8",
        "bubble_bg": "#1D4ED8",
        "bubble_text": "#F8FAFC"
    }
else:
    UI_THEME = {
        "canvas": EXEC_PALETTE["canvas"],
        "card": EXEC_PALETTE["white"],
        "sidebar": EXEC_PALETTE["white"],
        "title": EXEC_PALETTE["navy"],
        "text": EXEC_PALETTE["text_dark"],
        "muted": EXEC_PALETTE["text_muted"],
        "border": EXEC_PALETTE["grid"],
        "grid": EXEC_PALETTE["grid"],
        "accent_top": EXEC_PALETTE["navy"],
        "bar_kab": EXEC_PALETTE["navy"],
        "bar_kota": EXEC_PALETTE["teal"],
        "map_land": "#EDF2F7",
        "map_ocean": "#E2E8F0",
        "map_line": "#FFFFFF",
        "heat_low": "#F8FAFC",
        "filter_bg": "#F1F5F9",
        "filter_hover": "#E2E8F0",
        "filter_border": "#CBD5E1",
        "filter_focus": EXEC_PALETTE["navy"],
        "bubble_bg": EXEC_PALETTE["navy"],
        "bubble_text": "#FFFFFF"
    }

def style_fig(fig):
    """Menyelaraskan tampilan grafik Plotly & mencegah label sumbu bertumpuk."""
    fig.update_layout(
        paper_bgcolor=UI_THEME["card"],
        plot_bgcolor=UI_THEME["card"],
        font=dict(color=UI_THEME["text"], family="'DM Sans', sans-serif"),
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

def render_chart_header(chart_title, pengaruh_filter, deskripsi_chart, judul_popover=None):
    """Judul chart di kiri; tombol '!' di kanan berisi judul yang selaras, pengaruh filter & penjelasan chart."""
    judul_info = judul_popover or chart_title
    col_title, col_icon = st.columns([0.90, 0.10], vertical_alignment="center")
    with col_title:
        st.markdown(
            f"<div style='font-family:\"Plus Jakarta Sans\", sans-serif; font-size:16px; "
            f"font-weight:700; color:{UI_THEME['title']}; line-height:1.35;'>"
            f"{chart_title}</div>",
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

# Inject CSS Adaptif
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

div[data-testid="stMetric"] {{
    background-color: {UI_THEME['card']};
    border-top: 4px solid {UI_THEME['accent_top']};
    border-left: 1px solid {UI_THEME['border']};
    border-right: 1px solid {UI_THEME['border']};
    border-bottom: 1px solid {UI_THEME['border']};
    padding: 16px 20px;
    border-radius: 10px;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.12);
}}

div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] p {{
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: {UI_THEME['muted']} !important;
    font-weight: 600 !important;
}}

div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] div {{
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: {UI_THEME['title']} !important;
    font-weight: 800 !important;
    font-size: 1.65rem !important;
}}

section[data-testid="stSidebar"] {{
    background-color: {UI_THEME['sidebar']};
    border-right: 1px solid {UI_THEME['border']};
}}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] label p,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {{
    color: {UI_THEME['title']} !important;
    font-weight: 600 !important;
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

div[data-testid="stExpander"] {{
    background-color: {UI_THEME['card']};
    border: 1px solid {UI_THEME['border']};
    border-radius: 10px;
}}

div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p {{
    color: {UI_THEME['title']} !important;
}}
</style>
""", unsafe_allow_html=True)

# 5. Header & Penerapan 3 Filter Data
st.title("🏥 Dashboard Analitik Balita Stunting Provinsi Jawa Barat")
st.markdown(
    f"<p style='color:{UI_THEME['muted']}; font-size:16px;'>"
    "Pemantauan Spasial dan Tren Multi-Tahun (2014–2025) • Sumber: <b>Open Data Jawa Barat</b> "
    "(Klik ikon <b>!</b> di samping judul grafik untuk info filter & penjelasan grafik)"
    "</p>",
    unsafe_allow_html=True
)

df_year = df[df["tahun"] == filter_tahun].copy()
df_trend = df.copy()

if filter_tipe != "Semua":
    df_year = df_year[df_year["tipe_wilayah"] == filter_tipe]
    df_trend = df_trend[df_trend["tipe_wilayah"] == filter_tipe]

if filter_wilayah != "Semua Kabupaten/Kota":
    df_year = df_year[df_year["nama_kabupaten_kota"] == filter_wilayah]
    df_trend = df_trend[df_trend["nama_kabupaten_kota"] == filter_wilayah]

if filter_tahun == 2025:
    st.info("ℹ️ **Catatan Dataset:** Pada tahun **2025**, data resmi yang tersedia adalah **Jumlah Absolut Balita Stunting** (orang), sedangkan indikator **Persentase Prevalensi** tersedia hingga tahun **2024**.")

# 6. KPI Cards
c1, c2, c3, c4 = st.columns(4)
total_stunting = int(df_year["jumlah_balita_stunting"].sum())
has_persen = df_year["persentase_balita_stunting"].notna().any()
avg_persen = df_year["persentase_balita_stunting"].mean() if has_persen else np.nan
top_jumlah_wilayah = df_year.loc[df_year["jumlah_balita_stunting"].idxmax(), "nama_ringkas"]
top_persen_wilayah = (
    df_year.loc[df_year["persentase_balita_stunting"].idxmax(), "nama_ringkas"]
    if has_persen else "-"
)

c1.metric("Total Balita Stunting", f"{total_stunting:,} Anak", delta=f"Tahun {filter_tahun}")
c2.metric("Rata-Rata Prevalensi", f"{avg_persen:.2f}%" if has_persen else "Belum Tersedia")
c3.metric("Beban Kasus Tertinggi", top_jumlah_wilayah)
c4.metric("Prevalensi Tertinggi", top_persen_wilayah)

st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

# 7. Visualisasi 1 (Peta Spasial Scroll-Zoom Bebas) & Visualisasi 2 (Bar Chart Terurut dari Tertinggi)
r1_c1, r1_c2 = st.columns([1.15, 1])

with r1_c1:
    render_chart_header(
        chart_title=f"Sebaran Stunting di Jawa Barat ({filter_tahun})",
        pengaruh_filter="Dinamis mengikuti **Filter Tahun**, **Kategori Wilayah**, dan **Kabupaten/Kota**.",
        deskripsi_chart="Menampilkan peta sebaran spasial stunting di 27 Kabupaten/Kota Jawa Barat menggunakan gradasi warna dari **Teal** (rendah), **Gold** (menengah), hingga **Coral** (tinggi). Gunakan *scroll wheel* mouse untuk memperbesar (*zoom*) dan geser (*pan*) area peta."
    )
    color_col = "persentase_balita_stunting" if has_persen else "jumlah_balita_stunting"
    color_label = "Prevalensi (%)" if has_persen else "Jumlah (Anak)"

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
                "jumlah_balita_stunting": ":,",
                "persentase_balita_stunting": True
            },
            color_continuous_scale=[EXEC_PALETTE["teal"], EXEC_PALETTE["gold"], EXEC_PALETTE["coral"]],
            labels={
                "persentase_balita_stunting": "Prevalensi (%)",
                "jumlah_balita_stunting": "Jumlah (Anak)"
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
            hover_data={"jumlah_balita_stunting": ":,", "persentase_balita_stunting": True, "lat": False, "lon": False},
            color_continuous_scale=[EXEC_PALETTE["teal"], EXEC_PALETTE["gold"], EXEC_PALETTE["coral"]],
            size_max=28,
            labels={"persentase_balita_stunting": "Prevalensi (%)", "jumlah_balita_stunting": "Jumlah (Anak)"}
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
        height=430,
        margin=dict(l=10, r=10, t=15, b=15),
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
    st.caption("**Temuan Utama:** Wilayah bagian timur dan selatan Jawa Barat cenderung berada pada zona prevalensi tertinggi dibanding wilayah Bodebek.")

with r1_c2:
    render_chart_header(
        chart_title=f"10 Wilayah Kasus Stunting Tertinggi ({filter_tahun})",
        pengaruh_filter="Dinamis mengikuti **Filter Tahun**, **Kategori Wilayah**, dan **Kabupaten/Kota**.",
        deskripsi_chart="Menampilkan peringkat 10 wilayah dengan jumlah absolut anak stunting terbanyak (satuan orang) yang diurutkan dari nilai tertinggi di posisi atas, dengan pembeda warna untuk status administratif **Kabupaten** dan **Kota**."
    )
    top10 = df_year.sort_values("jumlah_balita_stunting", ascending=False).head(10).iloc[::-1]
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
    fig_bar.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False, textfont=dict(color=UI_THEME["text"]))
    fig_bar.update_layout(
        height=430,
        margin=dict(l=10, r=50, t=15, b=65),
        yaxis=dict(automargin=True, categoryorder="total ascending", tickfont=dict(size=11)),
        xaxis=dict(range=[0, top10["jumlah_balita_stunting"].max() * 1.20]),
        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5, title_text="")
    )
    st.plotly_chart(style_fig(fig_bar), use_container_width=True, theme=None)
    st.caption("**Temuan Utama:** Wilayah Kabupaten berpopulasi besar (seperti Kab. Garut, Kab. Bandung, dan Kab. Sukabumi) menyumbang jumlah kasus absolut tertinggi.")

st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

# 8. Visualisasi 3 (Line Chart Tren Waktu) & Visualisasi 4 (Scatter Plot)
r2_c1, r2_c2 = st.columns(2)

with r2_c1:
    render_chart_header(
        chart_title="Tren Jumlah Balita Stunting (2014–2025)",
        pengaruh_filter="**Tidak terpengaruh Filter Tahun** (selalu menampilkan deret waktu penuh 2014–2025), namun **terpengaruh Filter Kategori Wilayah** dan **Kabupaten/Kota**.",
        deskripsi_chart="Menampilkan grafik garis deret waktu (*time-series*) yang melacak perubahan akumulasi jumlah balita stunting dari tahun 2014 hingga 2025 secara terpisah antara kelompok **Kabupaten** dan **Kota**."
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
        margin=dict(l=75, r=20, t=15, b=70),
        yaxis=dict(automargin=True, title_standoff=15),
        legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5, title_text="")
    )
    st.plotly_chart(style_fig(fig_line), use_container_width=True, theme=None)
    st.caption("**Temuan Utama:** Tren penurunan jangka panjang mencapai titik terendah pada 2023 sebelum kembali meningkat signifikan (*rebound*) pada 2024–2025.")

with r2_c2:
    render_chart_header(
        chart_title=f"Jumlah Kasus vs Prevalensi Stunting ({filter_tahun})",
        pengaruh_filter="Dinamis mengikuti **Filter Tahun** (khusus 2014–2024), **Kategori Wilayah**, dan **Kabupaten/Kota**.",
        deskripsi_chart="Menampilkan plot sebar dua dimensi yang memetakan hubungan antara **Jumlah Balita Stunting** (sumbu horizontal X) dan **Persentase Prevalensi** (sumbu vertikal Y), dengan ukuran lingkaran yang merepresentasikan besar populasi kasus."
    )
    df_scat = df_year.dropna(subset=["persentase_balita_stunting"])
    if not df_scat.empty:
        fig_scatter = px.scatter(
            df_scat,
            x="jumlah_balita_stunting",
            y="persentase_balita_stunting",
            color="tipe_wilayah",
            size="jumlah_balita_stunting",
            hover_name="nama_ringkas",
            color_discrete_map={"Kabupaten": UI_THEME["bar_kab"], "Kota": EXEC_PALETTE["gold"]},
            labels={
                "jumlah_balita_stunting": "Jumlah Balita Stunting (Orang)",
                "persentase_balita_stunting": "Prevalensi Stunting (%)",
                "tipe_wilayah": ""
            }
        )
        fig_scatter.update_traces(marker=dict(opacity=0.85, line=dict(width=1, color="white")))
        fig_scatter.update_layout(
            height=400,
            margin=dict(l=65, r=20, t=15, b=70),
            yaxis=dict(automargin=True, title_standoff=15),
            legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5, title_text="")
        )
        st.plotly_chart(style_fig(fig_scatter), use_container_width=True, theme=None)
        st.caption("**Temuan Utama:** Jumlah kasus absolut tinggi tidak selalu sejalan dengan persentase prevalensi; beberapa wilayah Kota berada di kuadran atas.")
    else:
        st.warning("Scatter plot perbandingan persentase vs jumlah tersedia untuk tahun 2014–2024.")

st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

# 9. Visualisasi 5 (Heatmap Perkembangan Prevalensi Lintas Tahun - Urut Abjad)
render_chart_header(
    chart_title="Persentase Stunting per Wilayah (2014–2024)",
    pengaruh_filter="**Tidak terpengaruh Filter Tahun** (selalu menampilkan seluruh kolom 2014–2024), namun **terpengaruh Filter Kategori Wilayah** dan **Kabupaten/Kota**.",
    deskripsi_chart="Menampilkan matriks intensitas warna lintas tahun (2014–2024) yang berisi angka persentase prevalensi (%) untuk setiap Kabupaten/Kota, disusun secara alfabetis (A–Z) dari atas ke bawah."
)
pivot_heat = df_trend[df_trend["tahun"] <= 2024].pivot(
    index="nama_ringkas", columns="tahun", values="persentase_balita_stunting"
).sort_index(ascending=True)
dynamic_height = max(320, len(pivot_heat) * 26 + 80)

fig_heat = px.imshow(
    pivot_heat,
    aspect="auto",
    text_auto=".1f",
    color_continuous_scale=[UI_THEME["heat_low"], EXEC_PALETTE["teal"], EXEC_PALETTE["gold"], EXEC_PALETTE["coral"]],
    labels={"x": "Tahun", "y": "", "color": "Prevalensi (%)"}
)
fig_heat.update_traces(textfont=dict(size=10))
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
st.caption("**Temuan Utama:** Pergeseran warna secara horizontal dari Coral/Gold pada 2014–2018 menjadi dominan Teal setelah 2021 menunjukkan penurunan prevalensi yang merata.")

st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

# 10. Visualisasi 6 (Box Plot Distribusi) & Visualisasi 7 (Diverging Bar Chart Perubahan YoY)
r3_c1, r3_c2 = st.columns(2)

with r3_c1:
    render_chart_header(
        chart_title="Sebaran Prevalensi Stunting Tahunan (2014–2024)",
        pengaruh_filter="**Tidak terpengaruh Filter Tahun** (menampilkan sebaran lintas tahun 2014–2024), namun **terpengaruh Filter Kategori Wilayah** dan **Kabupaten/Kota**.",
        deskripsi_chart="Menampilkan ringkasan sebaran statistik prevalensi antar-wilayah tiap tahun berupa nilai median (garis tengah kotak), rentang antarkuartil 25%–75% (badan kotak), serta titik distribusi individual setiap daerah."
    )
    df_box = df_trend[df_trend["tahun"] <= 2024].dropna(subset=["persentase_balita_stunting"])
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
    st.caption("**Temuan Utama:** Ukuran kotak yang semakin mengecil tiap tahun menandakan disparitas antar-daerah berkurang, meski masih terdapat titik wilayah *outlier* di atas.")

with r3_c2:
    render_chart_header(
        chart_title=f"Perubahan Kasus Stunting ({filter_tahun - 1} → {filter_tahun})" if filter_tahun > 2014 else "Perubahan Kasus Stunting Tahunan",
        pengaruh_filter="Dinamis mengikuti **Filter Tahun** (menghitung selisih terhadap `Tahun - 1`), **Kategori Wilayah**, dan **Kabupaten/Kota**.",
        deskripsi_chart="Menampilkan grafik batang dua arah (*diverging bar*) yang mengukur selisih perubahan jumlah balita stunting dibandingkan satu tahun sebelumnya, dengan garis vertikal `0` sebagai batas pemisah kenaikan (kanan) dan penurunan (kiri)."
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
            color_discrete_map={
                "Meningkat": EXEC_PALETTE["coral"],
                "Menurun / Tetap": UI_THEME["bar_kota"]
            },
            labels={
                "selisih_kasus": "Selisih Kasus (Orang)",
                "nama_ringkas": "",
                "status_tren": ""
            }
        )
        fig_div.add_vline(x=0, line_width=1.2, line_color=UI_THEME["title"])
        fig_div.update_layout(
            height=400,
            margin=dict(l=10, r=25, t=15, b=65),
            yaxis=dict(automargin=True, categoryorder="total ascending", tickfont=dict(size=11)),
            legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5, title_text="")
        )
        st.plotly_chart(style_fig(fig_div), use_container_width=True, theme=None)
        st.caption(f"**Temuan Utama:** Batang Coral (kanan atas) menunjukkan daerah dengan lonjakan kasus tertinggi dibanding {filter_tahun - 1}, sedangkan Teal (kiri) menunjukkan penurunan.")
    else:
        st.info("Pilih tahun **2015 ke atas** untuk melihat perbandingan perubahan kasus tahunan (YoY).")

# 11. Eksplorasi Data Mentah
with st.expander("📂 Lihat Tabel Data Gabungan Terfilter"):
    st.dataframe(df_year.drop(columns=["nama_ringkas", "lat", "lon"]), use_container_width=True, hide_index=True)