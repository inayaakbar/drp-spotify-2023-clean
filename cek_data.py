import pandas as pd

df = pd.read_csv("spotify-2023.csv", encoding="latin1")

print("Ukuran data (baris, kolom):", df.shape)
print(df.head())

#Cek Kesehatan Data

print('===== CEK MISSING DATA ====')
print(df.isna().sum())
#Perbaikan
# 1. Mengisi sel yang kosong in_shazam_chart dengan 0.
df["in_shazam_charts"]=df["in_shazam_charts"].fillna(0)
# 2. Mengisi sel yang kosong key dengan modus.
modus_key=df["key"].mode()[0]
df["key"] = df["key"].fillna(modus_key)
print(df.isna().sum())

print('\n===== CEK DUPLICATE DATA ====')
print("jumlah data duplicate: ", df.duplicated().sum())

print('\n===== CEK PENULISAN DATA ====')
print("\n--- artist(s)_name ---")
print(df["artist(s)_name"].value_counts(dropna=False).head(15))
print("\n--- track_name ---")
print(df["track_name"].value_counts(dropna=False).head(15))
print("\n--- value counts key ---")
print(df["key"].value_counts(dropna=False))
print("\n--- value counts mode ---")
print(df["mode"].value_counts(dropna=False))
# Cek spasi di awal/akhir pada kolom teks utama
for col in ["track_name", "artist(s)_name", "key", "mode"]:
    spasi_aneh = df[col].dropna().astype(str).apply(lambda x: x != x.strip()).sum()
# Cek nilai bukan angka pada kolom yang terbaca str (streams, in_deezer_playlists, in_shazam_charts)
for col in ["streams", "in_deezer_playlists", "in_shazam_charts"]:
    bukan_digit = df[~df[col].astype(str).str.isdigit()][col].unique()
    print(f"{col}: {bukan_digit}")
# Perbaikan
# 1. Rapikan spasi awal/akhir pada kolom teks.
for col in ["track_name", "artist(s)_name", "key", "mode"]:
    df[col] = df[col].astype(str).str.strip()
# 2. Bersihkan koma lalu ubah streams, in_deezer_playlists, dan in_shazam_charts ke numerik
for col in ["streams", "in_deezer_playlists", "in_shazam_charts"]:
    df[col] = (
        df[col]
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    df[col] = pd.to_numeric(df[col], errors="coerce")
# 3. Hapus baris yang gagal jadi angka di streams 
df = df.dropna(subset=["streams"]).reset_index(drop=True)
df["streams"] = df["streams"].astype("int64")
print(df[["streams", "in_deezer_playlists", "in_shazam_charts"]].dtypes)
print(df[["streams", "in_deezer_playlists", "in_shazam_charts"]].isna().sum())
print("Jumlah baris sekarang:", len(df))

print('\n===== CEK KOLOM FLOAT ATAU INTEGER ====')
kolom_numerik = df.select_dtypes(include=["int64", "float64"]).columns
print(df[kolom_numerik].dtypes)
print(df[kolom_numerik].describe().T)
# Cek nilai tak wajar
for col in kolom_numerik:
    min_val = df[col].min()
    max_val = df[col].max()
    print(f"{col}: min = {min_val} | max = {max_val}")

# Periksa Data
print("Ukuran data (baris, kolom):", df.shape)
print(df.head())
print(df.info)

# OUTPUT DATA SEHAT
output_csv = "spotify-2023_clean.csv"
df.to_csv(output_csv, index=False, encoding="utf-8-sig")
print(f"\nDataset bersih berhasil disimpan ke: {output_csv}")
print("Ukuran akhir dataset bersih (baris, kolom):", df.shape)
