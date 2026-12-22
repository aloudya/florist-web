# main.py
import streamlit as st
from database import run_query

st.set_page_config(page_title="Florist DB", page_icon="🌸", layout="wide")

st.title("🌸 Sistem Manajemen Toko Bunga")
st.markdown("Proyek Tubes Basis Data — Toko Bunga Retail & Custom Bouquet")

# Sidebar navigasi (nanti bisa diganti st.navigation)
menu = st.sidebar.selectbox(
    "Pilih Halaman",
    ["Dashboard Stok", "Kasir Retail", "Pesanan Custom", "Laporan"]
)

if menu == "Dashboard Stok":
    st.header("📊 Stok Bahan Saat Ini")
    df = run_query("SELECT * FROM v_stok_item ORDER BY stok_layak_jual")
    st.dataframe(df, use_container_width=True)

    st.subheader("⚠️ Stok    Menipis")
    df_menipis = run_query("SELECT * FROM v_stok_menipis ORDER BY total_stok")
    st.dataframe(df_menipis, use_container_width=True)

elif menu == "Kasir Retail":
    st.header("🛒 Transaksi Retail")
    st.info("Halaman ini akan diisi form transaksi retail.")

elif menu == "Pesanan Custom":
    st.header("💐 Pesanan Custom")
    st.info("Halaman ini akan diisi form pesanan custom.")

elif menu == "Laporan":
    st.header("📈 Laporan Pendapatan")
    df = run_query("SELECT * FROM v_laporan_pendapatan_harian")
    st.dataframe(df, use_container_width=True)