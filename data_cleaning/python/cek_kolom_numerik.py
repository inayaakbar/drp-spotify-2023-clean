import pandas as pd

# Baca hasil tahap 01
df = pd.read_csv("data_cleaning/hasil tahap/01_hapus_duplikat.csv", encoding="latin1")

kolom_target_numerik = []

for col in kolom_target_numerik:
    if col in df.columns:
        nan_awal = df[col].isna().sum()

        # Bersihkan koma dan spasi berlebih jika kolom masih berupa teks
        if df[col].dtype == "object" or str(df[col].dtype) == "string":
            df[col] = df[col].astype(str).str.replace(",", "", regex=False).str.strip()

        # Ubah ke angka
        df[col] = pd.to_numeric(df[col], errors="coerce")
        print(f"{col}: {df[col].isna().sum() - nan_awal} nilai gagal jadi angka")

# Ambil semua kolom numerik
kolom_numerik = df.select_dtypes(include=["int64", "float64"]).columns

# Cek tipe data dan statistik deskriptif
print("\n=== TIPE DATA NUMERIK ===")
print(df[kolom_numerik].dtypes)

print("\n=== STATISTIK DESKRIPTIF ===")
print(df[kolom_numerik].describe().T)

# Cek nilai min dan max untuk deteksi nilai tak wajar
print("\n=== MIN & MAX ===")
for col in kolom_numerik:
    print(f"{col}: min = {df[col].min()} | max = {df[col].max()}")

# Simpan hasil tahap 2 
df.to_csv("data_cleaning/hasil tahap/02_cek_kolom_numerik.csv", index=False)
print("\nBerhasil disimpan ke: data_cleaning/hasil tahap/02_cek_kolom_numerik.csv")