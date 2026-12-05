"""Pengolahan data IHK transportasi BPS (2022=100)."""
from pathlib import Path
import pandas as pd

FILE = Path(__file__).with_name("gabungan_IHK_transportasi_BPS_2024_2026.csv")
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
KELOMPOK = {
    "Pembelian Kendaraan": "Pembelian Kendaraan",
    "Pengoperasian Peralatan Transportasi Pribadi": "Pengoperasian Kendaraan Pribadi",
    "Jasa Angkutan Penumpang": "Jasa Angkutan Penumpang",
    "Jasa Pengiriman Barang": "Jasa Pengiriman Barang",
    "Transportasi": "Transportasi (Umum)",
}
WILAYAH = {
    "Sumatera": ["Aceh", "Sumatera Utara", "Sumatera Barat", "Riau", "Jambi", "Sumatera Selatan",
                 "Bengkulu", "Lampung", "Kepulauan Bangka Belitung", "Kepulauan Riau"],
    "Jawa": ["DKI Jakarta", "Jawa Barat", "Jawa Tengah", "DI Yogyakarta", "Jawa Timur", "Banten"],
    "Bali & Nusa Tenggara": ["Bali", "Nusa Tenggara Barat", "Nusa Tenggara Timur"],
    "Kalimantan": ["Kalimantan Barat", "Kalimantan Tengah", "Kalimantan Selatan",
                   "Kalimantan Timur", "Kalimantan Utara"],
    "Sulawesi": ["Sulawesi Utara", "Sulawesi Tengah", "Sulawesi Selatan", "Sulawesi Tenggara",
                 "Gorontalo", "Sulawesi Barat"],
    "Maluku": ["Maluku", "Maluku Utara"],
    "Papua": ["Papua Barat", "Papua Barat Daya", "Papua", "Papua Selatan", "Papua Tengah",
              "Papua Pegunungan"],
}


def nama_provinsi(s):
    s = s.replace("PROV ", "").strip().title()
    return s.replace("Dki ", "DKI ").replace("Di Yogyakarta", "DI Yogyakarta")


def muat(path=FILE):
    """Ubah tabel lebar (satu kolom per bulan) menjadi tabel panjang yang rapi."""
    w = pd.read_csv(path, encoding="utf-8-sig", na_values=["-"])
    d = w.melt(id_vars=["Tahun", "Provinsi"], var_name="kolom", value_name="Indeks")
    d[["Kelompok", "Bulan"]] = d["kolom"].str.rsplit("_", n=1, expand=True)
    d = d[d["Bulan"].isin(BULAN)].copy()          # kolom "Tahunan" kosong, dibuang
    d["Indeks"] = pd.to_numeric(d["Indeks"], errors="coerce")
    d["Kelompok"] = d["Kelompok"].map(KELOMPOK)
    d["NoBulan"] = d["Bulan"].map({b: i + 1 for i, b in enumerate(BULAN)})
    d["Tanggal"] = pd.to_datetime(dict(year=d["Tahun"], month=d["NoBulan"], day=1))
    d["Provinsi"] = d["Provinsi"].map(nama_provinsi)
    peta = {p: k for k, ps in WILAYAH.items() for p in ps}
    d["Wilayah"] = d["Provinsi"].map(peta).fillna("Nasional")
    d = d.sort_values(["Provinsi", "Kelompok", "Tanggal"])
    g = d.groupby(["Provinsi", "Kelompok"])["Indeks"]
    d["Perubahan_MtM"] = (d["Indeks"] / g.shift(1) - 1) * 100
    d["Perubahan_YoY"] = (d["Indeks"] / g.shift(12) - 1) * 100
    # periode tanpa data sama sekali (mis. bulan yang belum terbit) tidak ditampilkan
    d = d[d.groupby("Tanggal")["Indeks"].transform("count") > 0]
    cols = ["Tanggal", "Tahun", "NoBulan", "Bulan", "Provinsi", "Wilayah", "Kelompok",
            "Indeks", "Perubahan_MtM", "Perubahan_YoY"]
    return d[cols].reset_index(drop=True)


if __name__ == "__main__":
    d = muat()
    d.to_csv(FILE.with_name("data_bersih.csv"), index=False)
    print(d.shape, d.Tanggal.min().date(), d.Tanggal.max().date(), "kosong:", d.Indeks.isna().sum())
