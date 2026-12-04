import pandas as pd
# 1. Baca data spotify-2023.csv dari folder data_cleaning
df = pd.read_csv("spotify-2023.csv", encoding="latin1")

# 2. Hapus data duplikat
df_tanpa_duplikat = df.drop_duplicates(keep="first").copy()

print("Jumlah baris awal:", len(df))
print("Jumlah baris setelah hapus duplikat:", len(df_tanpa_duplikat))

# 3. Simpan hasil ke folder hasil tahap
df_tanpa_duplikat.to_csv("data_cleaning/hasil tahap/01_hapus_duplikat.csv", index=False)
print("Berhasil disimpan ke: data_cleaning/hasil tahap/01_hapus_duplikat.csv")