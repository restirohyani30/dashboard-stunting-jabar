import plotly.graph_objects as go
import plotly.io as pio

# Palet Warna Resmi Berdasarkan Modul VISUAL_STYLE-1 (UNSAP_Exec_Theme)
EXEC_PALETTE = {
    "navy": "#1B365D",         # Primary Navy: Judul utama & data dominan
    "teal": "#008080",         # Secondary Teal: Data pembanding sekunder
    "gold": "#D99B26",         # Accent Gold: Penekanan khusus / target
    "indigo": "#4C51BF",       # Indigo: Kategori tambahan
    "coral": "#D9534F",        # Coral: Peringatan / prevalensi tinggi
    "text_dark": "#1A202C",    # Teks utama gelap
    "text_muted": "#4A5568",   # Neutral Slate: Label sumbu & subjudul
    "grid": "#E2E8F0",         # Garis bantu halus
    "canvas": "#F8FAFC",       # Latar belakang halaman
    "white": "#FFFFFF"         # Latar kartu & grafik
}

EXEC_COLORWAY = [
    EXEC_PALETTE["navy"],
    EXEC_PALETTE["teal"],
    EXEC_PALETTE["gold"],
    EXEC_PALETTE["indigo"],
    EXEC_PALETTE["coral"]
]

def register_health_theme():
    """Mendaftarkan template kustom 'jabar_exec_theme' ke Plotly."""
    exec_template = go.layout.Template()
    exec_template.layout = go.Layout(
        font=dict(
            family="'Plus Jakarta Sans', 'DM Sans', 'Inter', sans-serif",
            size=12,
            color=EXEC_PALETTE["text_dark"]
        ),
        title=dict(
            font=dict(
                family="'Plus Jakarta Sans', sans-serif",
                size=16,
                color=EXEC_PALETTE["navy"]
            ),
            x=0.01,
            y=0.96,
            xanchor="left",
            yanchor="top"
        ),
        paper_bgcolor=EXEC_PALETTE["white"],
        plot_bgcolor=EXEC_PALETTE["white"],
        colorway=EXEC_COLORWAY,
        xaxis=dict(
            showgrid=False,
            linecolor="#CBD5E0",
            linewidth=1,
            tickfont=dict(color=EXEC_PALETTE["text_muted"], size=11),
            title_font=dict(color=EXEC_PALETTE["text_muted"], size=12)
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor=EXEC_PALETTE["grid"],
            gridwidth=0.8,
            zeroline=False,
            tickfont=dict(color=EXEC_PALETTE["text_muted"], size=11),
            title_font=dict(color=EXEC_PALETTE["text_muted"], size=12)
        ),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
            title_text="",
            bgcolor="rgba(0,0,0,0)"
        ),
        hoverlabel=dict(
            bgcolor=EXEC_PALETTE["navy"],
            font_size=12,
            font_family="'DM Sans', sans-serif",
            font_color=EXEC_PALETTE["white"]
        ),
        margin=dict(l=40, r=30, t=75, b=75)
    )
    pio.templates["jabar_exec_theme"] = exec_template
    pio.templates.default = "jabar_exec_theme"