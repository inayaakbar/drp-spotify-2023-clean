import os
import glob
import pandas as pd
import numpy as np


def cari_file_bersih() -> str:
    """Mencari file CSV hasil pembersihan data di folder proyek."""
    kandidat_prioritas = [
        "data_cleaning/hasil tahap/04_cek_missing_data.csv",
        "data_cleaning/hasil tahap/03_standarisasi_teks.csv",
        "data_cleaning/hasil tahap/02_cek_kolom_numerik.csv",
        "data_cleaning/hasil tahap/01_hapus_duplikat.csv",
    ]
    for path in kandidat_prioritas:
        if os.path.exists(path):
            return path

    csv_tahap = sorted(glob.glob("data_cleaning/hasil tahap/*.csv"))
    if csv_tahap:
        return csv_tahap[-1]

    raise FileNotFoundError(
        "File CSV hasil cleaning tidak ditemukan. Periksa folder 'data_cleaning/hasil tahap/'."
    )


def kolom_pertama_ada(df: pd.DataFrame, kandidat: list[str]) -> str | None:
    """Mengembalikan nama kolom pertama yang tersedia pada dataset."""
    for col in kandidat:
        if col in df.columns:
            return col
    return None


def main() -> None:
    # ==================================================================
    # 1. PERSIAPAN DATA
    # Tujuan dashboard: memantau performa streams lagu Spotify 2023
    # berdasarkan waktu rilis, artis, serta keterlibatan playlist/charts.
    # ===================================================================
    input_path = cari_file_bersih()
    output_dir = "hasil_analisis"
    os.makedirs(output_dir, exist_ok=True)

    # Membaca dataset hasil data cleaning
    data = pd.read_csv(input_path)
    data.columns = [c.strip() for c in data.columns]

    # Menampilkan ringkasan awal dataset di terminal
    print("===== 5 DATA PERTAMA =====")
    print(data.head())

    print("\n===== UKURAN DATASET =====")
    print("Jumlah baris:", data.shape[0])
    print("Jumlah kolom:", data.shape[1])

    print("\n===== NAMA KOLOM =====")
    print(data.columns.tolist())

    # ==========================================================
    # 2. PEMETAAN KOLOM
    # Mengelompokkan kolom berdasarkan peran:
    # Waktu     : untuk melihat tren rilis
    # Angka     : untuk dihitung (streams, playlists, charts)
    # Kategori  : untuk pengelompokan (artist(s)_name)
    # Identitas : data unik / nama item (track_name)
    # ==========================================================
    col_identitas = kolom_pertama_ada(data, ["track_name", "song_name", "title"])
    col_kategori = kolom_pertama_ada(
        data, ["artist(s)_name", "artist_name", "artists_name", "artist"]
    )
    col_angka_utama = kolom_pertama_ada(data, ["streams", "stream"])
    col_playlists = kolom_pertama_ada(
        data, ["in_spotify_playlists", "spotify_playlists", "playlists"]
    )
    col_charts = kolom_pertama_ada(
        data, ["in_spotify_charts", "spotify_charts", "charts"]
    )
    col_tahun = kolom_pertama_ada(data, ["released_year", "year"])
    col_bulan = kolom_pertama_ada(data, ["released_month", "month"])
    col_hari = kolom_pertama_ada(data, ["released_day", "day"])

    pemetaan_kolom = {
        "Waktu": [c for c in [col_tahun, col_bulan, col_hari] if c is not None],
        "Angka": [c for c in [col_angka_utama, col_playlists, col_charts] if c is not None],
        "Kategori": [c for c in [col_kategori] if c is not None],
        "Identitas": [c for c in [col_identitas] if c is not None],
    }
    print("\n===== PEMETAAN KOLOM =====")
    for peran, daftar_kolom in pemetaan_kolom.items():
        print(f"{peran}: {daftar_kolom}")

    if col_angka_utama is None:
        raise ValueError("Kolom angka utama ('streams') tidak ditemukan pada dataset.")

    # Memastikan kolom angka bertipe numerik agar bisa dihitung
    data[col_angka_utama] = pd.to_numeric(data[col_angka_utama], errors="coerce")
    if col_playlists:
        data[col_playlists] = pd.to_numeric(data[col_playlists], errors="coerce")
    if col_charts:
        data[col_charts] = pd.to_numeric(data[col_charts], errors="coerce")

    data = data.dropna(subset=[col_angka_utama]).copy()

    # =======================================================================
    # 3. KOLOM TURUNAN
    # Membuat kolom Tahun, Bulan, Kuartal, dan Periode_Bulan dari waktu rilis
    # =======================================================================
    if col_tahun and col_bulan:
        tahun_num = pd.to_numeric(data[col_tahun], errors="coerce")
        bulan_num = pd.to_numeric(data[col_bulan], errors="coerce")
        hari_num = (
            pd.to_numeric(data[col_hari], errors="coerce").fillna(1)
            if col_hari
            else 1
        )
        tanggal_rilis = pd.to_datetime(
            {
                "year": tahun_num,
                "month": bulan_num,
                "day": hari_num,
            },
            errors="coerce",
        )
        data["Tahun"] = tahun_num.astype("Int64")
        data["Bulan"] = bulan_num.astype("Int64")
        data["Kuartal"] = tanggal_rilis.dt.to_period("Q").astype(str)
        data["Periode_Bulan"] = tanggal_rilis.dt.to_period("M").astype(str)
    elif col_tahun:
        tahun_num = pd.to_numeric(data[col_tahun], errors="coerce")
        data["Tahun"] = tahun_num.astype("Int64")
        data["Bulan"] = pd.NA
        data["Kuartal"] = pd.NA
        data["Periode_Bulan"] = tahun_num.astype(str)
    else:
        data["Tahun"] = pd.NA
        data["Bulan"] = pd.NA
        data["Kuartal"] = pd.NA
        data["Periode_Bulan"] = "Tidak Diketahui"

    print("\n===== KOLOM TURUNAN =====")
    print(data[["Tahun", "Bulan", "Kuartal", "Periode_Bulan"]].head())

    # ==========================================================
    # 4. PERHITUNGAN KPI
    # Menghitung indikator utama performa lagu dan streams
    # ==========================================================
    total_streams = data[col_angka_utama].sum()
    rata_rata_streams = data[col_angka_utama].mean()
    median_streams = data[col_angka_utama].median()
    jumlah_lagu = len(data)

    kpi_list = [
        {"Indikator": "Jumlah Lagu", "Nilai": jumlah_lagu},
        {"Indikator": "Total Streams", "Nilai": total_streams},
        {"Indikator": "Rata-rata Streams per Lagu", "Nilai": round(float(rata_rata_streams), 2)},
        {"Indikator": "Median Streams per Lagu", "Nilai": round(float(median_streams), 2)},
    ]

    if col_playlists:
        kpi_list.append(
            {"Indikator": "Total Spotify Playlists", "Nilai": data[col_playlists].sum()}
        )
        kpi_list.append(
            {
                "Indikator": "Rata-rata Spotify Playlists",
                "Nilai": round(float(data[col_playlists].mean()), 2),
            }
        )

    hasil_kpi = pd.DataFrame(kpi_list)
    print("\n===== KPI UTAMA =====")
    print(hasil_kpi)
    hasil_kpi.to_csv(os.path.join(output_dir, "01_kpi_utama.csv"), index=False)

    # ================================================================
    # 5. PENGELOMPOKAN (GROUPING)
    # Mengelompokkan data berdasarkan kategori artis, lalu mengurutkan
    # dari total streams terbesar ke terkecil
    # ================================================================
    if col_kategori:
        agg_kwargs = {
            "Jumlah_Lagu": (col_angka_utama, "count"),
            "Total_Streams": (col_angka_utama, "sum"),
            "Rata_Rata_Streams": (col_angka_utama, "mean"),
        }
        if col_playlists:
            agg_kwargs["Total_Playlists"] = (col_playlists, "sum")
            agg_kwargs["Rata_Rata_Playlists"] = (col_playlists, "mean")

        grouping_kategori = (
            data.groupby(col_kategori, dropna=False)
            .agg(**agg_kwargs)
            .reset_index()
            .sort_values(by="Total_Streams", ascending=False)
        )
        grouping_kategori["Rata_Rata_Streams"] = grouping_kategori[
            "Rata_Rata_Streams"
        ].round(2)
        if "Rata_Rata_Playlists" in grouping_kategori.columns:
            grouping_kategori["Rata_Rata_Playlists"] = grouping_kategori[
                "Rata_Rata_Playlists"
            ].round(2)

        print("\n===== GROUPING PER KATEGORI ARTIS =====")
        print(grouping_kategori.head(10))
        grouping_kategori.to_csv(
            os.path.join(output_dir, "02_grouping_artis.csv"), index=False
        )

    # ==========================================================
    # 6. ANALISIS TREN & PERINGKAT
    # Tabel per bulan & periode tertinggi
    # Tabel per tahun & pertumbuhan tahunan
    # Peringkat data dengan nilai tertinggi & porsi terbesar
    # ==========================================================

    # A. Tren Bulanan
    tren_bulanan = (
        data.groupby(["Tahun", "Kuartal", "Bulan", "Periode_Bulan"], dropna=False)
        .agg(
            Jumlah_Lagu=(col_angka_utama, "count"),
            Total_Streams=(col_angka_utama, "sum"),
            Rata_Rata_Streams=(col_angka_utama, "mean"),
        )
        .reset_index()
        .sort_values(by="Periode_Bulan", ascending=True)
    )
    tren_bulanan["Rata_Rata_Streams"] = tren_bulanan["Rata_Rata_Streams"].round(2)
    tren_bulanan["Peringkat_Streams"] = (
        tren_bulanan["Total_Streams"].rank(ascending=False, method="min").astype(int)
    )
    print("\n===== TREN BULANAN =====")
    print(tren_bulanan.head(10))
    tren_bulanan.to_csv(
        os.path.join(output_dir, "03_tren_bulanan.csv"), index=False
    )

    # B. Periode Bulanan Tertinggi
    periode_tertinggi = tren_bulanan.sort_values(
        by="Total_Streams", ascending=False
    ).head(1)
    print("\n===== PERIODE BULANAN TERTINGGI =====")
    print(periode_tertinggi)
    periode_tertinggi.to_csv(
        os.path.join(output_dir, "04_periode_tertinggi.csv"), index=False
    )

    # C. Tren Tahunan & Pertumbuhan per Tahun
    tren_tahunan = (
        data.dropna(subset=["Tahun"])
        .groupby("Tahun", as_index=False)
        .agg(
            Jumlah_Lagu=(col_angka_utama, "count"),
            Total_Streams=(col_angka_utama, "sum"),
            Rata_Rata_Streams=(col_angka_utama, "mean"),
        )
        .sort_values(by="Tahun", ascending=True)
    )
    tren_tahunan["Rata_Rata_Streams"] = tren_tahunan["Rata_Rata_Streams"].round(2)
    tren_tahunan["Selisih_Tahun_Lalu"] = tren_tahunan["Total_Streams"].diff()
    tren_tahunan["Pertumbuhan_Persen"] = (
        tren_tahunan["Total_Streams"].pct_change() * 100
    ).round(2)
    tren_tahunan["Peringkat_Tahun"] = (
        tren_tahunan["Total_Streams"].rank(ascending=False, method="min").astype(int)
    )
    print("\n===== PERTUMBUHAN TAHUNAN =====")
    print(tren_tahunan)
    tren_tahunan.to_csv(
        os.path.join(output_dir, "05_pertumbuhan_tahunan.csv"), index=False
    )

    # D. Peringkat Lagu dengan Nilai Tertinggi & Porsi Terbesar
    kolom_peringkat = [
        c for c in [col_identitas, col_kategori, "Tahun", col_angka_utama] if c is not None
    ]
    if col_playlists:
        kolom_peringkat.append(col_playlists)

    peringkat_tertinggi = (
        data[kolom_peringkat]
        .sort_values(by=col_angka_utama, ascending=False)
        .copy()
    )
    peringkat_tertinggi["Peringkat"] = np.arange(1, len(peringkat_tertinggi) + 1)
    peringkat_tertinggi["Porsi_Streams_Persen"] = (
        peringkat_tertinggi[col_angka_utama] / total_streams * 100
    ).round(4)
    print("\n===== PERINGKAT STREAMS TERTINGGI =====")
    print(peringkat_tertinggi.head(10))
    peringkat_tertinggi.to_csv(
        os.path.join(output_dir, "06_peringkat_tertinggi.csv"), index=False
    )

    print("\nProses analisis selesai. Input:", input_path)
    print("Semua file CSV hasil tersimpan di folder:", output_dir)


if __name__ == "__main__":
    main()