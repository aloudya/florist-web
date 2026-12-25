import streamlit as st
import pandas as pd
from database import get_connection

st.set_page_config(page_title="Analitik Item", layout="wide")

st.title("Analitik Item & Stok")

conn = get_connection()
if not conn:
    st.warning("Koneksi ke database belum tersedia. Harap pastikan server MySQL sudah berjalan.")
    st.stop()
else:
    conn.close()

tab1, tab2 = st.tabs([
    "Ranking Item Terlaris", 
    "Lihat Pelanggan Loyal"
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
            col1, col2, col3 = st.columns([1.4, 1, 1])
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
    st.header("Lihat Pelanggan Loyal (>5 Transaksi)")
    st.write("Menampilkan peringkat pelanggan yang paling sering melakukan transaksi (lebih dari 5 kali transaksi).")

    try:
        conn = get_connection()
        if not conn:
            st.stop()
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM v_pelanggan_loyal WHERE 1=1"
        params = []

        query += " ORDER BY total_transaksi DESC"

        cursor.execute(query, params)
        loyal_data = cursor.fetchall()

        if loyal_data:
            df_loyal = pd.DataFrame(loyal_data)

            c1, c2, c3 = st.columns(3)
            if len(df_loyal) >= 1:
                c1.metric("Pelanggan Terloyal", f"{df_loyal.iloc[0]['nama_pelanggan']}", f"{int(df_loyal.iloc[0]['total_transaksi'])} Transaksi")
            if len(df_loyal) >= 2:
                c2.metric("Peringkat 2", f"{df_loyal.iloc[1]['nama_pelanggan']}", f"{int(df_loyal.iloc[1]['total_transaksi'])} Transaksi")
            if len(df_loyal) >= 3:
                c3.metric("Peringkat 3", f"{df_loyal.iloc[2]['nama_pelanggan']}", f"{int(df_loyal.iloc[2]['total_transaksi'])} Transaksi")

            st.divider()

            st.subheader("Daftar Pelanggan Loyal (>5 Transaksi)")
            st.dataframe(df_loyal, use_container_width=True)
            st.caption(f"Menampilkan {len(df_loyal)} pelanggan dengan lebih dari 5 transaksi.")
        else:
            st.warning("Belum ada data pelanggan loyal (pelanggan dengan lebih dari 5 transaksi).")

    except Exception as e:
        st.error(f"Terjadi kesalahan database: {e}")
    finally:
        if 'conn' in locals() and conn and conn.is_connected():
            cursor.close()
            conn.close()
