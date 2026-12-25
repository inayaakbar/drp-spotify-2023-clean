# Dashboard Spotify 2023 (UAS Data Raya Pemrograman)

Dashboard interaktif berbasis **Streamlit** untuk mengeksplorasi dataset **Most Streamed Spotify Songs 2023**.

## Identitas
- **Nama:** Inaya Akbar
- **NIM:** 1305625046
- **Program Studi:** Matematika
- **Institusi:** Universitas Negeri Jakarta
- **Repositori:** https://github.com/inayaakbar/drp-spotify-2023-clean

## Struktur Berkas Utama
- `app.py`: Aplikasi dashboard Streamlit (sidebar filter, 4 kartu KPI, visualisasi Plotly, Pivot Table dengan ringkasan Total, dan tabel Data Bersih beserta tombol unduh CSV).
- `.streamlit/config.toml`: Konfigurasi tema ungu pastel dashboard.
- `requirements.txt`: Daftar dependensi Python.
- `catatan/`: Laporan studi kasus (`1305625046_Inaya Akbar_Laporan.docx`), skrip/berkas revisi `in_deezer_playlists`, dan catatan pendukung.

## Cara Menjalankan Streamlit
1. Buka folder proyek di VS Code dan aktifkan *virtual environment* (`venv315`) di PowerShell.
2. Pasang dependensi (jika belum):
   ```powershell
   python -m pip install -r requirements.txt