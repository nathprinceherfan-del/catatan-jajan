import json
import os
import streamlit as st

FILE_DATA = "data_jajan.json"


# --- BAGIAN LOGIKA & PENYIMPANAN DATA ---
def simpan_data(data_jajan):
    with open(FILE_DATA, "w", encoding="utf-8") as f:
        json.dump(data_jajan, f, indent=4)


def muat_data():
    if os.path.exists(FILE_DATA):
        try:
            with open(FILE_DATA, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def hitung_saldo(data_jajan, uang_jajan):
    total_jajan = sum(item["harga"] for item in data_jajan)
    sisa_uang = uang_jajan - total_jajan
    return total_jajan, sisa_uang


def grafik_per_jenis(data_jajan):
    if not data_jajan:
        return {}
    hasil = {}
    for item in data_jajan:
        jenis = item["jenis"]
        hasil[jenis] = hasil.get(jenis, 0) + item["harga"]
    return hasil


def tambah_jajan(data_jajan, hari, menu, jenis, harga):
    menu_bersih = menu.strip()
    if not menu_bersih:
        return False, "Nama makanan/minuman tidak boleh kosong!"
    if harga <= 0:
        return False, "Harga harus lebih dari Rp 0!"

    id_baru = max([item["id"] for item in data_jajan], default=0) + 1
    data_jajan.append({
        "id": id_baru,
        "hari": hari,
        "menu": menu_bersih,
        "jenis": jenis,
        "harga": int(harga),
    })
    simpan_data(data_jajan)
    return True, f"Catatan '{menu_bersih}' berhasil ditambahkan!"


def filter_jajan(data_jajan, filter_jenis, cari_menu):
    hasil = data_jajan
    if filter_jenis != "Semua":
        hasil = [x for x in hasil if x["jenis"] == filter_jenis]
    if cari_menu.strip():
        kata = cari_menu.strip().lower()
        hasil = [x for x in hasil if kata in x["menu"].lower()]
    return hasil


def hapus_jajan(data_jajan, id_hapus):
    data_baru = [x for x in data_jajan if x["id"] != id_hapus]
    simpan_data(data_baru)
    return data_baru


# --- BAGIAN TAMPILAN WEB STREAMLIT + HTML/CSS ---
st.set_page_config(
    page_title="Catatan Uang Jajan Kantin",
    page_icon="🍔",
    layout="centered"
)

st.markdown("""
    <style>
    .banner-header {
        background: linear-gradient(135deg, #2563eb, #1d4ed8);
        padding: 20px 24px;
        border-radius: 14px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.2);
    }
    .banner-header h1 { margin: 0; font-size: 1.7rem; color: white; }
    .banner-header p { margin: 6px 0 0 0; font-size: 0.95rem; opacity: 0.9; }
    .status-aman {
        background-color: #dcfce7;
        color: #166534;
        padding: 12px 16px;
        border-radius: 10px;
        font-weight: 600;
        border-left: 5px solid #16a34a;
        margin: 12px 0 20px 0;
    }
    .status-boncos {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 12px 16px;
        border-radius: 10px;
        font-weight: 600;
        border-left: 5px solid #dc2626;
        margin: 12px 0 20px 0;
    }
    </style>

    <div class="banner-header">
        <h1>🍔 Catatan Uang Jajan Kantin</h1>
        <p>Pantau pengeluaran jajan kantin mingguanmu biar nggak boncos!</p>
    </div>
""", unsafe_allow_html=True)

if "data_jajan" not in st.session_state:
    st.session_state.data_jajan = muat_data()

uang_jajan = st.number_input(
    "💰 Total Uang Jajan Minggu Ini (Rp)",
    min_value=0,
    value=100000,
    step=5000
)

total_terpakai, sisa_uang = hitung_saldo(st.session_state.data_jajan, uang_jajan)

col1, col2, col3 = st.columns(3)
col1.metric("Uang Jajan", f"Rp {uang_jajan:,}")
col2.metric("Total Terpakai", f"Rp {total_terpakai:,}")
col3.metric("Sisa Uang", f"Rp {sisa_uang:,}")

if sisa_uang >= 0:
    st.markdown('<div class="status-aman">✅ Aman! Pengeluaran jajanmu masih terkendali.</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="status-boncos">🚨 Waduuh! Pengeluaran jajanmu sudah melebihi batas (boncos)!</div>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📝 Catat & Riwayat Jajan", "📊 Ringkasan & Grafik"])

with tab1:
    st.subheader("Tambah Catatan Jajan")
    with st.form("form_jajan", clear_on_submit=True):
        c_hari, c_jenis = st.columns(2)
        with c_hari:
            hari = st.selectbox("Hari", ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"])
        with c_jenis:
            jenis = st.selectbox("Jenis", ["Makanan Berat", "Minuman", "Camilan"])

        menu = st.text_input("Nama Makanan / Minuman", placeholder="Contoh: Nasi Goreng / Es Teh")
        harga = st.number_input("Harga (Rp)", min_value=0, step=500)

        submitted = st.form_submit_button("+ Simpan Catatan Jajan", use_container_width=True)
        if submitted:
            sukses, pesan = tambah_jajan(st.session_state.data_jajan, hari, menu, jenis, harga)
            if sukses:
                st.success(pesan)
                st.rerun()
            else:
                st.error(pesan)

    st.divider()
    st.subheader("Riwayat Jajan")

    col_filter, col_cari = st.columns([1, 2])
    with col_filter:
        filter_jenis = st.selectbox("Filter Jenis", ["Semua", "Makanan Berat", "Minuman", "Camilan"])
    with col_cari:
        cari_menu = st.text_input("Cari Menu", placeholder="Ketik nama makanan...")

    hasil_filter = filter_jajan(st.session_state.data_jajan, filter_jenis, cari_menu)

    if not hasil_filter:
        st.info("Belum ada catatan jajan yang sesuai.")
    else:
        for item in hasil_filter:
            col_info, col_aksi = st.columns([4, 1])
            with col_info:
                st.write(f"**{item['menu']}** ({item['hari']} • {item['jenis']}) — **Rp {item['harga']:,}**")
            with col_aksi:
                if st.button("Hapus", key=f"hapus_{item['id']}"):
                    st.session_state.data_jajan = hapus_jajan(st.session_state.data_jajan, item["id"])
                    st.rerun()

with tab2:
    st.subheader("Grafik Pengeluaran per Jenis")
    data_grafik = grafik_per_jenis(st.session_state.data_jajan)
    if data_grafik:
        st.bar_chart(data_grafik)
    else:
        st.info("Belum ada data pengeluaran untuk ditampilkan di grafik.")
