# main.py
import streamlit as st
from database import run_query

st.set_page_config(page_title="Inventaris Toko Bunga", layout="wide")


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


halaman = st.navigation([
    st.Page("pages/Dashboard_Stok.py", title="Dashboard Stok", default=True),
    st.Page("pages/Kasir_Retail.py", title="Kasir Retail"),
    st.Page("pages/Kelola_Akun.py", title="Kelola Akun"),
    st.Page("pages/Kelola_Stok.py", title="Kelola Stok"),
    st.Page("pages/Kelola_Produksi.py", title="Kelola Produksi"),
    st.Page(pesanan_custom, title="Pesanan Custom", url_path="pesanan-custom"),
    st.Page(laporan, title="Laporan", url_path="laporan"),
])
st.sidebar.caption("Proyek Tubes Basis Data — Toko Bunga Retail & Custom Bouquet")
halaman.run()