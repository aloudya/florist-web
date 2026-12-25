# main.py
import streamlit as st
from auth import form_login, pengguna_aktif
from database import run_query
from ui import pasang_gaya

st.set_page_config(page_title="Inventaris Toko Bunga", layout="wide")
pasang_gaya()

if "user" not in st.session_state:
    st.session_state["user"] = None

if st.session_state["user"] is None:
    form_login()
    st.stop()

user = pengguna_aktif()
with st.sidebar:
    st.markdown(f"**{user['nama']}**  \nPeran: {user['role']}")
    if st.button("Keluar"):
        st.session_state["user"] = None
        st.rerun()


def pesanan_custom():
    st.title("Pesanan Custom")
    st.info("Halaman ini akan diisi form pesanan custom.")


def laporan():
    st.title("Laporan Pendapatan")
    df = run_query("SELECT * FROM v_laporan_pendapatan_harian")
    st.dataframe(df, width="stretch", hide_index=True, column_config={
        "Tanggal": st.column_config.DateColumn("Tanggal", format="DD MMM YYYY"),
        "Jumlah_Pembayaran": "Jumlah Pembayaran",
        "Jumlah_Pesanan": "Jumlah Pesanan",
        "Total_Pendapatan": st.column_config.NumberColumn("Total Pendapatan (Rp)", format="localized"),
    })


menu = {
    "Utama": [
        st.Page("pages/Dashboard_Stok.py", title="Dashboard Stok", default=True),
    ],
    "Transaksi": [
        st.Page("pages/Pesanan_Retail.py", title="Pesanan Retail"),
        st.Page("pages/Pesanan_Custom.py", title="Pesanan Custom"),
        st.Page("pages/Kelola_Pelanggan.py", title="Kelola Pelanggan"),
    ],
    "Inventaris & Resep": [
        st.Page("pages/Kelola_Bahan.py", title="Kelola Bahan"),
        st.Page("pages/Kelola_Resep.py", title="Kelola Resep"),
        st.Page("pages/Kelola_Stok.py", title="Kelola Stok"),
        st.Page("pages/Kelola_Produksi.py", title="Kelola Produksi"),
    ],
    "Analitik & Admin": [
        st.Page("pages/Analitik_Item.py", title="Analitik Item"),
        st.Page("pages/Laporan.py", title="Laporan"),
    ],
}

# Kelola Akun (termasuk tambah akun) hanya untuk Admin
if user["role"] == "Admin":
    menu["Analitik & Admin"].append(st.Page("pages/Kelola_Akun.py", title="Kelola Akun"))

halaman = st.navigation(menu)

st.sidebar.caption("Bunga satuan dan buket rangkaian. Proyek Basis Data.")
halaman.run()