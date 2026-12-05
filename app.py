import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data import BULAN, KELOMPOK, muat
from koordinat import TITIK

TUA, UTAMA, SEDANG, MUDA, PUCAT = "#0A2342", "#14427A", "#3F73B0", "#8FB3DC", "#DCE8F6"
SKALA = [PUCAT, MUDA, SEDANG, UTAMA, TUA]
BELI, OPR = "Pembelian Kendaraan", "Pengoperasian Kendaraan Pribadi"
ARTI = {
    BELI: "Harga saat membeli kendaraan, misalnya mobil, sepeda motor, dan sepeda.",
    OPR: "Biaya memakai kendaraan sendiri, misalnya bahan bakar, servis, dan suku cadang.",
    "Jasa Angkutan Penumpang": "Tarif angkutan umum untuk bepergian.",
    "Jasa Pengiriman Barang": "Tarif jasa kirim barang.",
    "Transportasi (Umum)": "Gabungan seluruh kelompok transportasi.",
}
SUMBER = "Sumber data: Badan Pusat Statistik (BPS), Indeks Harga Konsumen 38 Provinsi (2022=100), bps.go.id"
MENU = ["Beranda", "Ringkasan Nasional", "Peta Wilayah", "Perbandingan Provinsi",
        "Tren Waktu", "Panduan dan Data"]

st.set_page_config(page_title="Portal Analisis IHK Kendaraan", page_icon="📊", layout="wide")
st.markdown("""<style>
@property --a {syntax:'<integer>';initial-value:0;inherits:false}
@property --b {syntax:'<integer>';initial-value:0;inherits:false}
@keyframes muncul {from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:none}}
@keyframes hitung {from{--a:0;--b:0}}
@keyframes marka {to{background-position:-80px 0}}
@keyframes melaju {from{left:-8%} to{left:104%}}
.atas{background:#0A2342;color:#fff;border-bottom:4px solid #8FB3DC;border-radius:6px;padding:12px 20px;margin-bottom:14px}
.atas b{display:block;font-size:1.05rem;letter-spacing:.04em}.atas span{font-size:.82rem;color:#DCE8F6}
.hero{position:relative;overflow:hidden;background:linear-gradient(135deg,#0A2342,#14427A 60%,#3F73B0);
 color:#fff;border-radius:10px;padding:44px 34px 96px;animation:muncul .8s ease both}
.hero h1{color:#fff;font-size:clamp(1.35rem,2.8vw,2.2rem);line-height:1.3;max-width:900px;padding:0;margin:0 0 12px}
.hero p{color:#DCE8F6;max-width:720px;margin:0}
.jalan{position:absolute;left:0;right:0;bottom:0;height:34px;background:#061528}
.jalan:after{content:"";position:absolute;left:0;right:0;top:16px;height:3px;
 background:repeating-linear-gradient(90deg,#8FB3DC 0 40px,transparent 40px 80px);animation:marka 1.2s linear infinite}
.mobil{position:absolute;bottom:14px;width:78px;animation:melaju 11s linear infinite;z-index:2}
.kartu{background:#fff;color:#0A2342;border:1px solid #DCE8F6;border-top:4px solid #14427A;border-radius:8px;
 padding:15px 17px;margin:8px 0;min-height:158px;box-shadow:0 3px 12px rgba(10,35,66,.07);
 animation:muncul .7s ease both;transition:transform .2s,box-shadow .2s}
.kartu:hover{transform:translateY(-4px);box-shadow:0 10px 22px rgba(10,35,66,.14)}
.kartu small{display:block;color:#4A6285;line-height:1.45}.kartu .nilai{display:block;font-size:1.75rem;font-weight:700;margin:5px 0}
.hitung{animation:hitung 1.6s ease-out;counter-reset:a var(--a) b var(--b)}
.hitung:after{content:counter(a) "," counter(b,decimal-leading-zero)}
.pesan{background:#fff;color:#0A2342;border:1px solid #DCE8F6;border-left:5px solid #14427A;border-radius:6px;
 padding:13px 17px;margin:7px 0;animation:muncul .8s ease both}
.judul{border-bottom:2px solid #14427A;color:#0A2342;font-size:1.2rem;font-weight:700;padding-bottom:5px;margin:22px 0 8px}
.kaki{background:#0A2342;color:#DCE8F6;border-radius:6px;padding:14px 20px;margin-top:28px;font-size:.82rem}
section[data-testid="stSidebar"]{border-right:3px solid #14427A}
@keyframes tumbuh {from{width:0}}
.banding{background:#fff;border:1px solid #DCE8F6;border-radius:8px;padding:14px 18px;margin:8px 0;color:#0A2342}
.baris{display:flex;align-items:center;gap:10px;margin:7px 0}.baris>span{width:130px;font-size:.85rem}
.rel{flex:1;background:#EEF3FA;border-radius:20px;overflow:hidden}
.isi{border-radius:20px;color:#fff;font-weight:700;padding:5px 12px;text-align:right;white-space:nowrap;animation:tumbuh 1.4s ease-out}
.alur{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch}
.alur div{flex:1;min-width:130px;background:#14427A;color:#fff;border-radius:8px;text-align:center;padding:16px 8px;animation:muncul .7s ease both}
.alur div b{display:block;font-size:2rem}
@media (prefers-reduced-motion:reduce){.isi,.alur div,.hero,.kartu,.pesan,.mobil,.jalan:after,.hitung{animation:none}}
</style>""", unsafe_allow_html=True)


@st.cache_data
def ambil():
    return muat()


def angka(x, tanda=False):
    if pd.isna(x):
        return "Tidak tersedia"
    return (f"{x:+.2f}" if tanda else f"{x:.2f}").replace(".", ",")


def arah(x):
    if pd.isna(x):
        return "belum dapat dibandingkan"
    x = round(x, 2)
    return f"▲ naik {angka(x)}%" if x > 0 else f"▼ turun {angka(-x)}%" if x < 0 else "■ tetap"


def bergerak(x):
    """Angka yang menghitung naik (animasi CSS)."""
    if pd.isna(x):
        return "Tidak tersedia"
    a, b = divmod(round(x * 100), 100)
    return (f"<span class='hitung' style='--a:{a};--b:{b}' role='img' "
            f"aria-label='{angka(x)}'></span>")


def kartu(kolom, judul, nilai, ket="", tunda=0.0):
    kolom.markdown(f"<div class='kartu' style='animation-delay:{tunda}s'><small>{judul}</small>"
                   f"<span class='nilai'>{nilai}</span><small>{ket}</small></div>", unsafe_allow_html=True)


def pesan(teks, tunda=0.0):
    st.markdown(f"<div class='pesan' style='animation-delay:{tunda}s'>{teks}</div>", unsafe_allow_html=True)


def banding(baris):
    """Batang horizontal beranimasi; panjang dihitung dari nol."""
    atas = max([v for _, v, _ in baris if pd.notna(v)] or [1])
    html = "".join(f"<div class='baris'><span>{n}</span><div class='rel'><div class='isi' "
                   f"style='width:{(v / atas * 100) if pd.notna(v) else 0:.1f}%;background:{w}'>{angka(v)}</div></div></div>"
                   for n, v, w in baris)
    st.markdown(f"<div class='banding'>{html}</div>", unsafe_allow_html=True)


def meter(nilai, sebelum, nama, acu=None, tinggi=290):
    """Spidometer indeks; garis putih menandai angka pembanding."""
    atas = max(135, float(df["Indeks"].quantile(.99)))
    g = dict(axis=dict(range=[90, atas]), bar=dict(color=TUA, thickness=.3),
             steps=[dict(range=[90, 100], color=PUCAT), dict(range=[100, 115], color=MUDA),
                    dict(range=[115, atas], color=SEDANG)])
    if acu is not None:
        g["threshold"] = dict(value=acu, line=dict(color="white", width=5), thickness=.85)
    d = dict(reference=sebelum, valueformat=".2f", increasing=dict(color=UTAMA), decreasing=dict(color=SEDANG))
    ada = pd.notna(sebelum)
    fig = go.Figure(go.Indicator(mode="gauge+number+delta" if ada else "gauge+number", value=nilai,
                                 number=dict(valueformat=".2f"), delta=d if ada else None, gauge=g))
    fig.update_layout(title=dict(text=nama, font_size=15), height=tinggi, separators=",.",
                      paper_bgcolor="white", font_color=TUA, margin=dict(l=30, r=30, t=60, b=10))
    st.plotly_chart(fig, theme=None)


def judul(teks, cara=""):
    st.markdown(f"<div class='judul'>{teks}</div>", unsafe_allow_html=True)
    if cara:
        with st.popover("ⓘ Cara membaca"):
            st.write(cara)


def tampil(fig, nama, tinggi=420):
    fig.update_layout(title=nama, height=tinggi, separators=",.", paper_bgcolor="white", plot_bgcolor="white",
                      font_color=TUA, margin=dict(l=10, r=10, t=70, b=50), legend_title_text="")
    st.plotly_chart(fig, theme=None)
    st.caption("Sumber: BPS")


def pindah(tujuan):
    st.session_state["menu"] = tujuan


df = ambil()
awal, akhir = df["Tanggal"].min(), df["Tanggal"].max()
semua_prov = sorted(df.loc[df["Provinsi"] != "Indonesia", "Provinsi"].unique())
nasional = df[df["Provinsi"] == "Indonesia"].set_index(["Tanggal", "Kelompok"])


def nama_bulan(t):
    return f"{BULAN[t.month - 1]} {t.year}"


# Pilihan pengguna tetap tersimpan saat berpindah menu
for k in ["tahun", "bulan", "prov", "kel"]:
    if k in st.session_state:
        st.session_state[k] = st.session_state[k]

st.sidebar.markdown("### MENU UTAMA")
menu = st.sidebar.radio("Menu", MENU, key="menu", label_visibility="collapsed")

periode, label, pilih, kel = akhir, nama_bulan(akhir), [], BELI
if menu in MENU[1:5]:
    st.sidebar.markdown("### SARING DATA")
    daftar_tahun = sorted((int(t) for t in df["Tahun"].unique()), reverse=True)
    tahun = st.sidebar.selectbox("Tahun", daftar_tahun, key="tahun")
    tersedia = df[df["Tahun"] == tahun].sort_values("NoBulan")["Bulan"].unique().tolist()
    if st.session_state.get("bulan") not in tersedia:
        st.session_state["bulan"] = tersedia[-1]
    bulan = st.sidebar.selectbox("Bulan", tersedia, key="bulan")
    pilih = st.sidebar.multiselect("Provinsi (kosongkan untuk semua)", semua_prov, key="prov")
    kel = st.sidebar.selectbox("Kelompok pengeluaran", list(KELOMPOK.values()), key="kel")
    st.sidebar.caption(ARTI[kel])
    periode = pd.Timestamp(int(tahun), BULAN.index(bulan) + 1, 1)
    label = f"{bulan} {tahun}"

prov = df[df["Provinsi"].isin(pilih or semua_prov)]
kini = prov[prov["Tanggal"] == periode]
if pilih:
    acuan = prov.groupby(["Tanggal", "Kelompok"], as_index=False)["Indeks"].mean()
    nama_acuan = "rata-rata provinsi terpilih"
else:
    acuan = df[df["Provinsi"] == "Indonesia"][["Tanggal", "Kelompok", "Indeks"]]
    nama_acuan = "angka nasional BPS"
seri = acuan.pivot(index="Tanggal", columns="Kelompok", values="Indeks").sort_index()
mtm = (seri / seri.shift(1) - 1) * 100
yoy = (seri / seri.shift(12) - 1) * 100


def ranking(k):
    r = kini[kini["Kelompok"] == k].dropna(subset=["Indeks"]).sort_values("Indeks", ascending=False)
    return r.assign(Peringkat=r["Indeks"].rank(ascending=False, method="min").astype(int))


st.markdown("<div class='atas'><b>PORTAL ANALISIS INDEKS HARGA KENDARAAN BERMOTOR</b>"
            "<span>Media informasi publik berbasis data BPS · Karya tugas akademik, bukan situs resmi instansi pemerintah"
            "</span></div>", unsafe_allow_html=True)
if menu in MENU[1:5]:
    st.markdown(f"## {menu}")
    st.caption(f"Periode: {label} · Angka acuan: {nama_acuan} · Indeks 2022=100 (bukan harga dalam rupiah)")

# ================= BERANDA =================
if menu == "Beranda":
    mobil = ("<svg class='mobil' viewBox='0 0 80 34'><path fill='#DCE8F6' d='M6 26V18l12-3 10-10h22l13 11 "
             "11 3v7z'/><circle cx='22' cy='27' r='6' fill='#8FB3DC'/><circle cx='60' cy='27' r='6' fill='#8FB3DC'/></svg>")
    st.markdown("<div class='hero'><h1>Analisis Perkembangan Indeks Harga Pembelian Kendaraan Bermotor "
                "di Indonesia Berdasarkan Data BPS</h1><p>Lihat dengan mudah bagaimana harga kendaraan dan biaya "
                f"pemakaiannya berubah di 38 provinsi, {nama_bulan(awal)} sampai {nama_bulan(akhir)}.</p>"
                f"{mobil}<div class='jalan'></div></div>", unsafe_allow_html=True)
    judul(f"Sekilas Data Nasional, {label}")
    c = st.columns(4)
    for i, k in enumerate([BELI, OPR]):
        r = nasional.loc[(akhir, k)]
        kartu(c[i], f"Indeks {k}", bergerak(r["Indeks"]),
              f"{arah(r['Perubahan_YoY'])} dibanding setahun sebelumnya", i * .15)
    kartu(c[2], "Cakupan wilayah", f"{len(semua_prov)} Provinsi", "ditambah angka nasional Indonesia", .3)
    kartu(c[3], "Rentang data", f"{df['Tanggal'].nunique()} Bulan",
          f"{nama_bulan(awal)} sampai {nama_bulan(akhir)}", .45)
    judul(f"Tingkat Harga: 2022 dibanding {label}", "Tahun 2022 diberi nilai 100. Batang lebih panjang berarti harga lebih tinggi. Ini indeks, bukan rupiah.")
    banding([("Dasar 2022", 100.0, MUDA),
             ("Beli kendaraan", nasional.loc[(akhir, BELI), "Indeks"], UTAMA),
             ("Pakai kendaraan", nasional.loc[(akhir, OPR), "Indeks"], TUA)])

    judul("Layanan Informasi")
    isi = [("Ringkasan Nasional", "🏛️"), ("Peta Wilayah", "🗺️"), ("Perbandingan Provinsi", "📊"),
           ("Tren Waktu", "📈"), ("Panduan dan Data", "📘")]
    for kol, (nama, ikon), i in zip(st.columns(5), isi, range(5)):
        kol.markdown(f"<div class='kartu' style='min-height:110px;text-align:center;animation-delay:{i*.12}s'>"
                     f"<span class='nilai'>{ikon}</span><b>{nama}</b></div>", unsafe_allow_html=True)
        kol.button("Buka", key=f"buka{i}", on_click=pindah, args=(nama,))

# ================= RINGKASAN =================
elif menu == "Ringkasan Nasional":
    lalu = periode - pd.DateOffset(months=1)
    judul("Spidometer Indeks", "Jarum biru gelap adalah indeks saat ini. Angka kecil adalah selisih poin dari bulan lalu. 100 sama dengan rata-rata 2022.")
    for kol, k in zip(st.columns(2), [BELI, OPR]):
        with kol:
            meter(seri.at[periode, k], seri[k].get(lalu, float("nan")), k)

    kiri, kanan = st.columns(2)
    with kiri:
        judul("Lima Kelompok Transportasi", "Kelopak lebih panjang berarti indeks lebih tinggi. Sumbu dimulai dari 80.")
        v = seri.loc[periode].reindex(list(KELOMPOK.values()))
        pendek = ["Pembelian", "Pengoperasian", "Angkutan", "Pengiriman", "Transportasi"]
        fig = go.Figure(go.Barpolar(r=v.values, theta=pendek, marker_color=[TUA, UTAMA, SEDANG, MUDA, "#2B5C94"],
                                    hovertemplate="%{theta}: %{r:.2f}<extra></extra>"))
        fig.update_layout(polar=dict(radialaxis=dict(range=[80, float(v.max()) + 3])))
        tampil(fig, f"Diagram mawar, {label}", 430)
    with kanan:
        judul("Provinsi Naik atau Turun", f"Jumlah provinsi menurut perubahan {kel} dari bulan lalu.")
        p = kini[kini["Kelompok"] == kel]["Perubahan_MtM"].dropna().round(2)
        if len(p):
            nilai = [int((p > 0).sum()), int((p == 0).sum()), int((p < 0).sum())]
            fig = go.Figure(go.Pie(labels=["▲ Naik", "■ Tetap", "▼ Turun"], values=nilai, hole=.58, sort=False,
                                   marker=dict(colors=[TUA, MUDA, SEDANG], line=dict(color="white", width=2)),
                                   textinfo="label+value", hovertemplate="%{label}: %{value} provinsi<extra></extra>"))
            tampil(fig, f"{kel}", 430)
        else:
            st.info("Belum ada bulan pembanding.")

    r = ranking(BELI)
    if len(r):
        judul("Tertinggi dan Terendah: Pembelian Kendaraan")
        a, z = r.iloc[0], r.iloc[-1]
        banding([(f"▲ {a.Provinsi}", a.Indeks, TUA), ("Rata-rata provinsi", r["Indeks"].mean(), SEDANG),
                 (f"▼ {z.Provinsi}", z.Indeks, MUDA)])

    s = seri[BELI].loc[:periode].dropna()
    if len(s) > 1:
        judul("Tangga Perubahan Indeks Pembelian", "Balok tengah menunjukkan tambahan atau pengurangan poin indeks pada tiap tahun.")
        ujung = s.groupby(s.index.year).last()
        naik = ujung.diff()
        naik.iloc[0] = ujung.iloc[0] - s.iloc[0]
        x = ["Awal data"] + [str(t) for t in ujung.index] + [label]
        y = [s.iloc[0]] + list(naik) + [s.iloc[-1]]
        fig = go.Figure(go.Waterfall(x=x, y=y, measure=["absolute"] + ["relative"] * len(ujung) + ["total"],
                                     text=[angka(y[0])] + [angka(i, True) for i in naik] + [angka(y[-1])],
                                     textposition="outside", increasing=dict(marker=dict(color=SEDANG)),
                                     decreasing=dict(marker=dict(color=MUDA)), totals=dict(marker=dict(color=TUA))))
        fig.update_yaxes(range=[s.min() - 3, s.max() + 2], title="Indeks (sumbu tidak dari nol)")
        fig.update_xaxes(type="category")
        tampil(fig, f"Dari {nama_bulan(s.index[0])} sampai {label}", 420)

# ================= PETA =================
elif menu == "Peta Wilayah":
    judul(f"Sebaran Indeks {kel}", "semakin gelap warna biru, semakin tinggi indeksnya. Arahkan kursor untuk rincian.")
    r = ranking(kel)
    gerak = st.toggle("▶️ Mode animasi dari bulan ke bulan", key="gerak")
    d = prov[prov["Kelompok"] == kel].dropna(subset=["Indeks"]) if gerak else r
    d = d.sort_values("Tanggal").assign(Periode=lambda x: x["Tanggal"].dt.strftime("%Y-%m"))
    rentang = (d["Indeks"].min(), d["Indeks"].max())
    anim = "Periode" if gerak else None
    info = {"Indeks": ":.2f", "Perubahan_MtM": ":.2f"}
    berkas = Path(__file__).with_name("indonesia_38_provinsi.geojson")
    geo, kunci_nama = None, None
    if berkas.exists():
        geo = json.loads(berkas.read_text(encoding="utf-8"))
        rapi = lambda s: "".join(c for c in str(s).lower() if c.isalpha()).replace("provinsi", "")
        cocok = {rapi(p): p for p in semua_prov}
        props = geo["features"][0]["properties"]
        kunci_nama = max(props, key=lambda p: sum(rapi(f["properties"].get(p)) in cocok
                                                  for f in geo["features"]))
        for f in geo["features"]:
            f["id"] = cocok.get(rapi(f["properties"].get(kunci_nama)), "?")
        kena = {f["id"] for f in geo["features"]}
        hilang = sorted(set(d["Provinsi"]) - kena)
        if hilang:
            st.info("Belum cocok dengan GeoJSON: " + ", ".join(hilang))
    if geo:
        fig = px.choropleth_map(d, geojson=geo, locations="Provinsi", color="Indeks",
                                color_continuous_scale=SKALA, range_color=rentang,
                                animation_frame=anim, hover_data=info, map_style="carto-positron",
                                center={"lat": -2.3, "lon": 118}, zoom=3.4, opacity=.85)
        jenis = "Peta choropleth"
    else:
        d = d.assign(lat=d["Provinsi"].map(lambda p: TITIK[p][0]),
                     lon=d["Provinsi"].map(lambda p: TITIK[p][1]), Ukuran=14)
        fig = px.scatter_map(d, lat="lat", lon="lon", color="Indeks", size="Ukuran", size_max=14,
                             hover_name="Provinsi", animation_frame=anim,
                             hover_data={**info, "lat": False, "lon": False, "Ukuran": False},
                             color_continuous_scale=SKALA, range_color=rentang,
                             map_style="carto-positron", center={"lat": -2.3, "lon": 118}, zoom=3.4)
        jenis = "Peta titik"
    tampil(fig, f"{jenis}: indeks {kel} (2022=100)" + ("" if gerak else f", {label}"), 540)

    judul("Cek Provinsi Anda")
    nama = st.selectbox("Pilih provinsi", list(pilih or semua_prov), key="cek")
    x = r[r["Provinsi"] == nama]
    if len(x):
        x = x.iloc[0]
        kiri, kanan = st.columns([3, 2])
        with kiri:
            lalu = x["Indeks"] / (1 + x["Perubahan_MtM"] / 100) if pd.notna(x["Perubahan_MtM"]) else float("nan")
            meter(x["Indeks"], lalu, f"{nama} (garis putih: {nama_acuan})", acu=seri.at[periode, kel], tinggi=330)
        with kanan:
            kartu(st, "Peringkat (1 = tertinggi)", f"🏅 {x['Peringkat']} / {len(r)}", label)
            kartu(st, "Setahun terakhir", arah(x["Perubahan_YoY"]), "", .15)

# ================= PERBANDINGAN =================
elif menu == "Perbandingan Provinsi":
    r = ranking(kel)
    t1, t4, t2, t3 = st.tabs(["Peringkat", "Beli vs Pakai", "Antarwilayah", "Tabel Rinci"])
    with t1:
        judul(f"Peringkat Indeks {kel}", "batang lebih panjang berarti indeks lebih tinggi.")
        for kol, d, nama, warna, urut in zip(st.columns(2), [r.head(10), r.tail(10)],
                                             ["10 indeks tertinggi", "10 indeks terendah"],
                                             [UTAMA, SEDANG], ["total ascending", "total descending"]):
            with kol:
                fig = px.bar(d, x="Indeks", y="Provinsi", orientation="h", color_discrete_sequence=[warna],
                             labels={"Indeks": "Indeks (2022=100)"})
                fig.update_traces(texttemplate="%{x:.2f}", textposition="inside", hovertemplate="%{y}: %{x:.2f}")
                fig.update_yaxes(categoryorder=urut)
                tampil(fig, nama)
        if len(r) < 20:
            st.caption("Provinsi yang ditampilkan kurang dari 20, sehingga kedua daftar dapat memuat provinsi yang sama.")
    with t4:
        judul("Jarak antara Biaya Beli dan Biaya Pakai", "Satu garis satu provinsi. Semakin panjang garis, semakin besar jarak kedua indeks.")
        w = kini[kini["Kelompok"].isin([BELI, OPR])].pivot(index="Provinsi", columns="Kelompok", values="Indeks").dropna()
        w = w.sort_values(BELI)
        xs, ys = [], []
        for p_, b_ in w.iterrows():
            xs += [b_[BELI], b_[OPR], None]
            ys += [p_, p_, None]
        fig = go.Figure(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=PUCAT, width=5), showlegend=False, hoverinfo="skip"))
        for k, warna, bentuk in [(BELI, TUA, "circle"), (OPR, SEDANG, "diamond")]:
            fig.add_trace(go.Scatter(x=w[k], y=w.index, mode="markers", name=k, marker=dict(color=warna, size=11, symbol=bentuk),
                                     hovertemplate="%{y}: %{x:.2f}"))
        fig.update_xaxes(title="Indeks (2022=100)")
        fig.update_layout(legend=dict(orientation="h", y=1.02))
        tampil(fig, label, max(430, 22 * len(w) + 150))
    with t2:
        judul("Mosaik Wilayah", "Semakin gelap, semakin tinggi indeks. Ukuran kotak provinsi sama. Klik wilayah untuk memperbesar.")
        fig = px.treemap(r.assign(Jumlah=1), path=[px.Constant("Indonesia"), "Wilayah", "Provinsi"], values="Jumlah",
                         color="Indeks", color_continuous_scale=SKALA)
        fig.update_traces(texttemplate="%{label}<br>%{color:.2f}", hovertemplate="%{label}: %{color:.2f}<extra></extra>")
        tampil(fig, f"{kel}, {label} (warna wilayah: rata-rata sederhana)", 560)
    with t3:
        judul("Tabel Rinci Seluruh Kelompok")
        t = kini.pivot(index=["Provinsi", "Wilayah"], columns="Kelompok", values="Indeks").reset_index()
        t = t.merge(r[["Provinsi", "Peringkat", "Perubahan_MtM", "Perubahan_YoY"]], on="Provinsi", how="left")
        t = t.sort_values("Peringkat").rename(columns={"Perubahan_MtM": "Perubahan bulanan (%)",
                                                      "Perubahan_YoY": "Perubahan tahunan (%)"})
        st.caption(f"Peringkat dan perubahan dihitung untuk kelompok: {kel}")
        st.dataframe(t, hide_index=True, column_config={
            k: (st.column_config.ProgressColumn(k, format="%.2f", min_value=0.0, max_value=float(df["Indeks"].max()))
                if k in KELOMPOK.values() else st.column_config.NumberColumn(format="%.2f"))
            for k in t.select_dtypes("float").columns})
        st.download_button("⬇️ Unduh tabel (CSV)", t.to_csv(index=False), "tabel_provinsi.csv", "text/csv")
        st.caption(SUMBER)

# ================= TREN =================
elif menu == "Tren Waktu":
    c = st.columns(3)
    kartu(c[0], f"Indeks {kel}", bergerak(seri.at[periode, kel]), label)
    kartu(c[1], "Dibanding bulan sebelumnya", arah(mtm.at[periode, kel]), "perubahan bulanan", .15)
    kartu(c[2], "Dibanding bulan sama tahun lalu", arah(yoy.at[periode, kel]), "perubahan tahunan", .3)
    opsi = list(seri.index)
    a, z = st.select_slider("Rentang waktu grafik perkembangan", options=opsi, value=(opsi[0], opsi[-1]),
                            format_func=nama_bulan)
    pot = seri.loc[a:z]
    t1, t2, t3, t4 = st.tabs(["Perkembangan", "Antar Tahun", "Kalender Perubahan", "Gerak Provinsi"])
    with t1:
        judul("Perkembangan Bulanan", "garis menanjak berarti harga cenderung naik. Tekan tombol putar untuk animasi.")
        garis = list(dict.fromkeys([kel, BELI, OPR]))
        warna = [TUA, SEDANG, MUDA]

        def jejak(n):
            return [go.Scatter(x=pot.index[:n], y=pot[k].iloc[:n], name=k, mode="lines+markers",
                               line=dict(color=warna[i], width=3, dash=["solid", "dash", "dot"][i]),
                               hovertemplate="%{x|%m/%Y}: %{y:.2f}") for i, k in enumerate(garis)]

        fig = go.Figure(jejak(len(pot)))
        fig.frames = [go.Frame(data=jejak(n), name=str(n)) for n in range(1, len(pot) + 1)]
        isi = pot[garis]
        pad = max((isi.max().max() - isi.min().min()) * .1, .5)
        fig.update_xaxes(range=[a - pd.Timedelta(days=15), z + pd.Timedelta(days=15)])
        fig.update_yaxes(range=[isi.min().min() - pad, isi.max().max() + pad], title="Indeks (2022=100)")
        fig.update_layout(legend=dict(orientation="h", y=-.15), updatemenus=[dict(
            type="buttons", x=0, y=1.12, xanchor="left", buttons=[dict(label="▶ Putar animasi", method="animate",
            args=[None, dict(frame=dict(duration=180, redraw=False), mode="immediate")])])])
        tampil(fig, "Perkembangan indeks per bulan", 480)
    with t2:
        judul("Perbandingan Antar Tahun", "bandingkan posisi bulan yang sama pada tahun berbeda.")
        th = pd.DataFrame({"Bulan": [BULAN[i.month - 1] for i in seri.index],
                           "Tahun": seri.index.year, "Indeks": seri[kel].values})
        th = th.pivot(index="Tahun", columns="Bulan", values="Indeks").reindex(columns=BULAN)
        fig = go.Figure()
        for i, (y, baris) in enumerate(th.iterrows()):
            fig.add_trace(go.Scatterpolar(r=list(baris), theta=BULAN, name=str(y), mode="lines+markers",
                                          line=dict(color=[MUDA, SEDANG, TUA][i % 3], width=3),
                                          hovertemplate="%{theta}: %{r:.2f}"))
        lo, hi = th.min().min(), th.max().max()
        fig.update_layout(polar=dict(radialaxis=dict(range=[lo - 1, hi + .5]),
                                     angularaxis=dict(direction="clockwise")))
        tampil(fig, f"Roda tahunan indeks {kel} (pusat tidak dimulai dari nol)", 540)
    with t3:
        judul("Kalender Perubahan Bulanan (%)", "angka positif berarti naik, negatif berarti turun; biru lebih gelap berarti nilai lebih tinggi.")
        m = mtm[kel]
        kal = pd.DataFrame({"Tahun": m.index.year.astype(str), "Bulan": [BULAN[i.month - 1] for i in m.index],
                            "P": m.values}).pivot(index="Tahun", columns="Bulan", values="P").reindex(columns=BULAN)
        fig = px.imshow(kal, text_auto=".2f", aspect="auto", color_continuous_scale=SKALA, labels=dict(color="%"))
        fig.update_traces(hovertemplate="%{x} %{y}: %{z:.2f}%<extra></extra>")
        tampil(fig, f"Persentase perubahan {kel}", 340)
        st.caption("Rumus: (Indeks sekarang − Indeks sebelumnya) ÷ Indeks sebelumnya × 100%. Kotak kosong: tidak tersedia.")

    with t4:
        judul("Gelembung Bergerak", "Satu titik satu provinsi. Ke kanan: indeks pembelian naik. Ke atas: indeks pengoperasian naik. Tekan putar.")
        g = prov[prov["Kelompok"].isin([BELI, OPR]) & prov["Tanggal"].between(a, z)]
        g = g.pivot(index=["Tanggal", "Provinsi"], columns="Kelompok", values="Indeks").dropna().reset_index().sort_values("Tanggal")
        g["Periode"] = g["Tanggal"].dt.strftime("%Y-%m")
        fig = px.scatter(g, x=BELI, y=OPR, animation_frame="Periode", animation_group="Provinsi", hover_name="Provinsi",
                         hover_data={BELI: ":.2f", OPR: ":.2f", "Periode": False}, color_discrete_sequence=[UTAMA],
                         range_x=[g[BELI].min() - 1, g[BELI].max() + 1], range_y=[g[OPR].min() - 1, g[OPR].max() + 1])
        fig.update_traces(marker=dict(size=14, opacity=.75, line=dict(color="white", width=1)))
        tampil(fig, "Pergerakan 38 provinsi" if not pilih else "Pergerakan provinsi terpilih", 560)

# ================= PANDUAN =================
else:
    st.markdown("## Panduan dan Data")
    judul("Cara Membaca Indeks")
    banding([("Dasar 2022", 100.0, MUDA), ("Contoh: naik 8%", 108.0, UTAMA)])
    st.caption("Indeks bukan harga rupiah. Indeks tinggi berarti kenaikan sejak 2022 lebih besar.")
    judul("Alur Pengolahan Data")
    langkah = [("📥", "Data BPS"), ("🧹", "Pembersihan"), ("🔄", "Susun per bulan"), ("🧮", "Hitung perubahan"), ("📊", "Visualisasi")]
    st.markdown("<div class='alur'>" + "".join(f"<div style='animation-delay:{i*.2}s'><b>{ik}</b>{n}</div>"
                for i, (ik, n) in enumerate(langkah)) + "</div>", unsafe_allow_html=True)
    with st.expander("Arti kelompok pengeluaran"):
        for k, v in ARTI.items():
            st.markdown(f"**{k}**: {v}")
    with st.expander("Catatan metode"):
        st.markdown("Tanda `-` dianggap kosong. Baris INDONESIA dipakai sebagai angka nasional. "
                    "Rata-rata provinsi dan wilayah dihitung tanpa pembobotan.")
    judul("Unduh Data")
    st.download_button("⬇️ Unduh data bersih (CSV)", df.to_csv(index=False), "data_bersih.csv", "text/csv")
    st.caption(SUMBER)

st.markdown(f"<div class='kaki'><b>{SUMBER}</b><br>Disusun untuk keperluan tugas akademik visualisasi data. "
            "Bukan publikasi resmi BPS atau instansi pemerintah.</div>", unsafe_allow_html=True)
