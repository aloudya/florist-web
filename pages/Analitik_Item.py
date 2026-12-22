import streamlit as st
import pandas as pd
from database import get_connection

st.set_page_config(page_title="Analitik Item", page_icon="📊", layout="wide")

st.title("Analitik Item & Stok")

conn = get_connection()
if not conn:
    st.warning("⚠️ Koneksi ke database belum tersedia. Harap pastikan server MySQL sudah berjalan.")
    st.stop()
else:
    conn.close()

tab1, tab2 = st.tabs([
    "Ranking Item Terlaris", 
    "Riwayat Pemakaian Stok"
])

with tab1:
    st.header("Ranking Item Terlaris")
    st.write("Peringkat penjualan bahan & item berdasarkan total unit yang terjual / digunakan dalam pesanan.")

    try:
        conn = get_connection()
        if not conn:
            st.stop()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM v_ranking_item_terlaris ORDER BY peringkat_rank ASC")
        data = cursor.fetchall()

        if data:
            df = pd.DataFrame(data)

            # Highlight Top 3
            col1, col2, col3 = st.columns(3)
            if len(df) >= 1:
                col1.metric("Top 1 Terlaris", f"{df.iloc[0]['nama_item']}", f"{int(df.iloc[0]['total_terjual'])} unit terjual")
            if len(df) >= 2:
                col2.metric("Top 2 Terlaris", f"{df.iloc[1]['nama_item']}", f"{int(df.iloc[1]['total_terjual'])} unit terjual")
            if len(df) >= 3:
                col3.metric("Top 3 Terlaris", f"{df.iloc[2]['nama_item']}", f"{int(df.iloc[2]['total_terjual'])} unit terjual")

            st.divider()

            # Chart Visualization
            st.subheader("Visualisasi Penjualan Per Item")
            chart_df = df.sort_values(by="total_terjual", ascending=True)
            st.bar_chart(chart_df, x="nama_item", y="total_terjual", color="kategori", horizontal=True)

            # Data Table
            st.subheader("Tabel Peringkat Lengkap")
            st.dataframe(df, use_container_width=True)

        else:
            st.info("Belum ada data penjualan item.")

    except Exception as e:
        st.error(f"Terjadi kesalahan database: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

with tab2:
    st.header("Riwayat Pemakaian Stok")
    st.write("Catatan log pemakaian stok batch untuk transaksi retail maupun pesanan custom (FEFO).")

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Filters
        c1, c2 = st.columns(2)
        with c1:
            search_item = st.text_input("🔍 Cari Nama Item:", "")
        with c2:
            jenis_pesanan = st.selectbox("Filter Jenis Pesanan:", ["Semua", "retail", "custom"])

        query = "SELECT * FROM v_riwayat_pemakaian_stok WHERE 1=1"
        params = []

        if search_item:
            query += " AND nama_item LIKE %s"
            params.append(f"%{search_item}%")

        if jenis_pesanan != "Semua":
            query += " AND jenis_pesanan = %s"
            params.append(jenis_pesanan)

        query += " ORDER BY id_pakai DESC"

        cursor.execute(query, params)
        riwayat_data = cursor.fetchall()

        if riwayat_data:
            df_riwayat = pd.DataFrame(riwayat_data)
            st.dataframe(df_riwayat, use_container_width=True)
            st.caption(f"Menampilkan {len(df_riwayat)} catatan pemakaian stok.")
        else:
            st.warning("Tidak ada riwayat pemakaian stok yang sesuai.")

    except Exception as e:
        st.error(f"Terjadi kesalahan database: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()
