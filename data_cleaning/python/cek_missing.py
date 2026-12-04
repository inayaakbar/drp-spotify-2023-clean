import pandas as pd

# Baca hasil dari tahap 03
df = pd.read_csv("data_cleaning/hasil tahap/03_standarisasi_teks.csv", encoding="latin1")

# Cek jumlah missing value awal tiap kolom
print("=== CEK MISSING DATA AWAL ===")
print(df.isna().sum())

# Isi nilai kosong pada in_shazam_charts dengan 0
if "in_shazam_charts" in df.columns:
    df["in_shazam_charts"] = df["in_shazam_charts"].fillna(0)

# Isi nilai kosong pada key dengan modus 
if "key" in df.columns and not df["key"].mode().empty:
    modus_key = df["key"].mode()[0]
    df["key"] = df["key"].fillna(modus_key)

# Cek sisa missing value setelah perbaikan
print("\n=== CEK MISSING DATA SETELAH PERBAIKAN ===")
print(df.isna().sum())

# Simpan hasil tahap 4 tanpa kolom index
df.to_csv("data_cleaning/hasil tahap/04_cek_missing_data.csv", index=False)
print("\nSelesai disimpan ke: data_cleaning/hasil tahap/04_cek_missing_data.csv")