from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard Spotify 2023", page_icon="🎧", layout="wide")

WARNA_UNGU_PASTEL = ["#9B7EDE", "#C3B1E1", "#E5B8D0", "#9BC4E2", "#F2C68D"]

KANDIDAT_DATA = [
    Path("data_cleaning/hasil tahap/04_cek_missing_data.csv"),
    Path("data_cleaning/hasil tahap/03_standarisasi_teks.csv"),
    Path("data_cleaning/hasil tahap/02_cek_kolom_numerik.csv"),
    Path("data_cleaning/hasil tahap/01_hapus_duplikat.csv"),
    Path("spotify-2023.csv"),
]

KOLOM_ANGKA = [
    "artist_count",
    "released_year",
    "released_month",
    "released_day",
    "in_spotify_playlists",
    "in_spotify_charts",
    "streams",
    "in_apple_playlists",
    "in_apple_charts",
    "in_deezer_playlists",
    "in_deezer_charts",
    "in_shazam_charts",
    "bpm",
    "danceability_%",
    "valence_%",
    "energy_%",
    "acousticness_%",
    "instrumentalness_%",
    "liveness_%",
    "speechiness_%",
]

KOLOM_TAHUN_TGL = {"released_year", "released_month", "released_day"}

def bersihkan_angka(series: pd.Series) -> pd.Series:
    teks = (
        series.astype(str)
        .str.replace("\u00a0", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    return pd.to_numeric(teks, errors="coerce")

def format_singkat(nilai: float) -> str:
    if pd.isna(nilai):
        return "0"
    abs_val = abs(float(nilai))
    if abs_val >= 1_000_000_000:
        return f"{nilai / 1_000_000_000:,.2f} Miliar".replace(",", ".")
    if abs_val >= 1_000_000:
        return f"{nilai / 1_000_000:,.2f} Juta".replace(",", ".")
    return f"{nilai:,.0f}".replace(",", ".")

def format_titik(nilai: float) -> str:
    if pd.isna(nilai):
        return "0"
    return f"{nilai:,.0f}".replace(",", ".")

@st.cache_data
def muat_data():
    path = next((p for p in KANDIDAT_DATA if p.exists()), None)
    if path is None:
        return None, None

    df = None
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            df = pd.read_csv(path, sep=None, engine="python", encoding=enc)
            break
        except UnicodeDecodeError:
            continue
    if df is None:
        return None, str(path)

    df.columns = [c.strip() for c in df.columns]
    for kol in KOLOM_ANGKA:
        if kol in df.columns:
            df[kol] = bersihkan_angka(df[kol])
    if "streams" in df.columns:
        df["streams_num"] = df["streams"]
    return df, str(path)

def rapikan_grafik(fig):
    fig.update_layout(
        separators=",.",
        plot_bgcolor="#FCF9FF",
        paper_bgcolor="#FCF9FF",
        margin=dict(l=10, r=10, t=50, b=10),
        legend_title_text="",
    )
    return fig

df, sumber_path = muat_data()
if df is None:
    st.error("File data bersih tidak ditemukan. Periksa path di data_cleaning/hasil tahap/.")
    st.stop()

# --- SIDEBAR FILTER & FONT ---
st.sidebar.header("🔎 Filter & Tampilan")
mode_font = st.sidebar.selectbox("Gaya font", ["Cambria (Elegan)", "Rounded / Lucu"])
font_stack = (
    "Cambria, 'Times New Roman', Georgia, serif"
    if mode_font == "Cambria (Elegan)"
    else "'Comic Sans MS', 'Trebuchet MS', 'Segoe UI', cursive, sans-serif"
)

st.markdown(
    f"""
    <style>
        html, body, [class*="css"], .stMarkdown, .stMetric, .stButton, .stSelectbox {{
            font-family: {font_stack} !important;
        }}
        [data-testid="stMetricValue"] {{
            font-size: 1.45rem !important;
            color: #2B2438 !important;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

df_filter = df.copy()

if "released_year" in df_filter.columns:
    tahun_vals = sorted(df_filter["released_year"].dropna().astype(int).unique().tolist())
    if tahun_vals:
        pilih_tahun = st.sidebar.multiselect("Tahun rilis", tahun_vals, default=tahun_vals)
        if not pilih_tahun:
            st.warning("Pilih minimal satu tahun rilis di sidebar.")
            st.stop()
        df_filter = df_filter[df_filter["released_year"].isin(pilih_tahun)]

if "mode" in df_filter.columns:
    mode_vals = sorted(df_filter["mode"].dropna().astype(str).unique().tolist())
    if mode_vals:
        pilih_mode = st.sidebar.multiselect("Mode tangga nada", mode_vals, default=mode_vals)
        if not pilih_mode:
            st.warning("Pilih minimal satu mode tangga nada di sidebar.")
            st.stop()
        df_filter = df_filter[df_filter["mode"].astype(str).isin(pilih_mode)]

if "artist_count" in df_filter.columns:
    min_art = int(df_filter["artist_count"].dropna().min())
    max_art = int(df_filter["artist_count"].dropna().max())
    if min_art < max_art:
        rentang_art = st.sidebar.slider("Jumlah artis kolaborasi", min_art, max_art, (min_art, max_art))
        df_filter = df_filter[df_filter["artist_count"].between(rentang_art[0], rentang_art[1])]

if df_filter.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Longgarkan filter di sidebar.")
    st.stop()

# --- HEADER & KPI ---
st.title("🎧 Dashboard Spotify 2023")
st.caption(
    f"Sumber: `{sumber_path}` · Baris awal: {format_titik(len(df))} · "
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Jumlah Lagu", format_titik(len(df_filter)))
if "artist(s)_name" in df_filter.columns:
    k2.metric("Artis Unik", format_titik(df_filter["artist(s)_name"].nunique()))
if "streams_num" in df_filter.columns:
    total_s = df_filter["streams_num"].sum()
    rata_s = df_filter["streams_num"].mean()
    k3.metric("Total Streams", format_singkat(total_s), help=format_titik(total_s))
    k4.metric("Rata-rata Streams", format_singkat(rata_s), help=format_titik(rata_s))

st.divider()

# --- TAB ---
tab1, tab2, tab3 = st.tabs(["📈 Visualisasi", "🧮 Pivot Table", "📄 Data Bersih"])

with tab1:
    if "artist(s)_name" in df_filter.columns and "streams_num" in df_filter.columns:
        top_n = st.slider("Tampilkan berapa artis teratas?", 5, 20, 10)
        top_artis = (
            df_filter.groupby("artist(s)_name", as_index=False)["streams_num"]
            .sum()
            .nlargest(top_n, "streams_num")
            .sort_values("streams_num")
        )
        fig_artis = px.bar(
            top_artis,
            x="streams_num",
            y="artist(s)_name",
            orientation="h",
            title=f"{top_n} Artis dengan Total Streams Tertinggi",
            labels={"streams_num": "Total Streams", "artist(s)_name": "Artis"},
            color_discrete_sequence=[WARNA_UNGU_PASTEL[0]],
        )
        st.plotly_chart(rapikan_grafik(fig_artis), width="stretch")

    if {"released_year", "streams_num"}.issubset(df_filter.columns):
        tren = (
            df_filter.dropna(subset=["released_year"])
            .groupby("released_year", as_index=False)["streams_num"]
            .sum()
            .sort_values("released_year")
        )
        fig_tren = px.line(
            tren,
            x="released_year",
            y="streams_num",
            markers=True,
            title="Tren Total Streams per Tahun Rilis",
            labels={"released_year": "Tahun Rilis", "streams_num": "Total Streams"},
            color_discrete_sequence=[WARNA_UNGU_PASTEL[2]],
        )
        st.plotly_chart(rapikan_grafik(fig_tren), width="stretch")

with tab2:
    st.subheader("Pivot Table Perbandingan Variabel")
    if {"released_year", "streams_num"}.issubset(df_filter.columns):
        c_opsi1, c_opsi2 = st.columns([2, 2])
        index_opsi = [c for c in ["mode", "key", "artist_count"] if c in df_filter.columns]
        idx_col = c_opsi1.selectbox("Baris kategori", index_opsi if index_opsi else [df_filter.columns[0]])
        hanya_terbaru = c_opsi2.checkbox("Fokus 10 tahun rilis terbaru (agar tidak melebar)", value=True)

        df_piv = df_filter.dropna(subset=["released_year"]).copy()
        df_piv["released_year"] = df_piv["released_year"].astype(int)
        if hanya_terbaru:
            top_tahun = sorted(df_piv["released_year"].unique())[-10:]
            df_piv = df_piv[df_piv["released_year"].isin(top_tahun)]

        pivot_df = pd.pivot_table(
            df_piv,
            index=idx_col,
            columns="released_year",
            values="streams_num",
            aggfunc="sum",
            fill_value=0,
            margins=True,
            margins_name="Total",
        )
        st.dataframe(pivot_df, width="stretch")
        st.caption(
            "Cara baca: tiap sel = total streams pada kategori & tahun tersebut; "
            "baris/kolom `Total` = penjumlahan seluruh kategori/tahun yang tampil."
        )
    else:
        st.info("Kolom pivot belum tersedia pada dataset ini.")

with tab3:
    kol_cfg = {}
    for kol in KOLOM_ANGKA:
        if kol in df_filter.columns:
            if kol in KOLOM_TAHUN_TGL:
                kol_cfg[kol] = st.column_config.NumberColumn(kol, format="%d")
            else:
                kol_cfg[kol] = st.column_config.NumberColumn(kol, format="localized")

    st.dataframe(df_filter, hide_index=True, column_config=kol_cfg, width="stretch")
    csv_bytes = df_filter.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Unduh data terfilter (CSV)",
        data=csv_bytes,
        file_name="spotify_2023_terfilter.csv",
        mime="text/csv",
    )