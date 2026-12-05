# Dashboard IHK Pembelian Kendaraan Bermotor (BPS, 2022=100)

## Cara menjalankan (di laptop)
1. Pasang Python 3.10 atau lebih baru (centang "Add Python to PATH").
2. Ekstrak ZIP, buka folder `dashboard_ihk` di VS Code, buka Terminal.
3. `pip install -r requirements.txt`
4. `streamlit run app.py` (browser terbuka di http://localhost:8501). Peta latar butuh internet.

## Isi folder
- `app.py` : tampilan dashboard
- `data.py` : pembersihan data (`python data.py` menghasilkan `data_bersih.csv`)
- `koordinat.py` : perkiraan titik tengah 38 provinsi untuk peta titik
- `.streamlit/config.toml` : tema warna

## Mengaktifkan peta choropleth (wilayah berwarna)
Tanpa file tambahan, peta tampil sebagai peta titik. Untuk choropleth:
1. Unduh GeoJSON 38 provinsi, misalnya dari repo yang dibahas di
   https://dev.to/denyherianto/geojson-topojson-maps-of-indonesia-38-provinces-591n (periksa lisensinya).
2. Simpan di folder ini dengan nama `indonesia_38_provinsi.geojson`, lalu muat ulang halaman.
3. Jika muncul peringatan provinsi belum cocok, samakan ejaan nama di file GeoJSON.

## Online agar bisa dibuka masyarakat
Unggah seluruh isi folder ke repository GitHub, buka https://share.streamlit.io, pilih repo dan `app.py`, klik Deploy.

## Tips mengejar nilai A+
- Alur presentasi: masalah → data → pembersihan → ringkasan nasional → antarprovinsi → tren → kesimpulan.
- Tunjukkan interaksi langsung: ganti bulan, putar animasi peta, garis tren, dan gelembung, lalu cek satu provinsi.
- Jelaskan arti indeks: 110 = tingkat harga 10% di atas rata-rata 2022; bukan rupiah.
- Jelaskan beda angka nasional BPS dan rata-rata sederhana provinsi.
- Jangan menyimpulkan penyebab kenaikan tanpa sumber pendukung.
- Cantumkan tautan tabel BPS yang Anda unduh beserta tanggal aksesnya.
- Pahami `data.py` (melt, pct perubahan) karena biasanya ditanyakan dosen.

## Susunan menu
| Menu | Visualisasi |
|---|---|
| Beranda | Spanduk beranimasi, angka berjalan, batang pembanding |
| Ringkasan Nasional | Spidometer, diagram mawar, donat, tertinggi/terendah, diagram tangga (waterfall) |
| Peta Wilayah | Peta dan spidometer provinsi |
| Perbandingan Provinsi | Peringkat, dumbbell beli vs pakai, treemap wilayah, tabel |
| Tren Waktu | Garis beranimasi, radar, kalender perubahan, gelembung bergerak |
| Panduan dan Data | Infografis dan unduhan |
