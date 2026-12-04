import pandas as pd

# Baca hasil dari tahap 02
df = pd.read_csv("data_cleaning/hasil tahap/02_cek_kolom_numerik.csv", encoding="latin1")

# Cek sebaran nilai kolom teks utama sebelum distandarisasi
for col in ["artist(s)_name", "track_name", "key", "mode"]:
    print(f"\n--- {col} ---")
    print(df[col].value_counts(dropna=False).head(10))

# Cek spasi berlebih di awal/akhir pada kolom teks utama
for col in ["track_name", "artist(s)_name", "key", "mode"]:
    spasi_aneh = df[col].dropna().astype(str).apply(lambda x: x != x.strip()).sum()
    print(f"Spasi berlebih di '{col}': {spasi_aneh}")

# Standarisasi teks: hapus spasi berlebih dan samakan format huruf 
for col in ["track_name", "artist(s)_name", "key", "mode"]:
    df[col] = df[col].str.strip().str.title()

# Simpan hasil tahap 3 
df.to_csv("data_cleaning/hasil tahap/03_standarisasi_teks.csv", index=False)
print("Berhasil disimpan ke: data_cleaning/hasil tahap/03_standarisasi_teks.csv")