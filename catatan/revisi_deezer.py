from pathlib import Path
import pandas as pd

src = Path("data_cleaning/hasil tahap/04_cek_missing_data.csv")
df = pd.read_csv(src, sep=None, engine="python")

s = (
    df["in_deezer_playlists"]
    .astype(str)
    .str.replace("\u00a0", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)
df["in_deezer_playlists"] = pd.to_numeric(s, errors="coerce")

out = Path("catatan")
out.mkdir(exist_ok=True)
df.to_csv(out / "04_cek_missing_data_revisi_deezer.csv", index=False)

nan_cnt = int(df["in_deezer_playlists"].isna().sum())
ket = (
    f"Revisi kolom in_deezer_playlists dari string/koma menjadi numerik "
    f"({df['in_deezer_playlists'].dtype}), jumlah NaN={nan_cnt}. "
    "File tugas lama tidak ditimpa.\n"
)
(out / "keterangan_revisi_deezer.txt").write_text(ket, encoding="utf-8")
print(ket)