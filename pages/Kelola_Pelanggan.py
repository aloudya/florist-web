import streamlit as st
import mysql.connector
import pandas as pd
from database import get_connection, run_query

st.set_page_config(page_title="Kelola Pelanggan", layout="wide")
st.title("Kelola Pelanggan")
st.caption("Tambah pelanggan baru dan cari pelanggan")

# =================== FITUR 4 ===================
st.header("1) Tambah Pelanggan Baru")

with st.form("form_tambah_pelanggan", clear_on_submit=True):
    col1, col2 = st.columns([1.4, 1])
    with col1:
        nama_baru = st.text_input("Nama Pelanggan *", placeholder="contoh: Bunga Citra")
    with col2:
        hp_baru = st.text_input("No HP *", placeholder="contoh: 089988776655", max_chars=15)
    alamat_baru = st.text_area("Alamat", placeholder="contoh: Jl. Sudirman No. 1", height=80)

    submit_tambah = st.form_submit_button("✓ Simpan Pelanggan", type="primary")

    if submit_tambah:
        if not nama_baru.strip() or not hp_baru.strip():
            st.error("! Nama dan No HP wajib diisi.")
        else:
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.callproc("sp_tambah_pelanggan", (nama_baru, hp_baru, alamat_baru or None))
                for result in cursor.stored_results():
                    rows = result.fetchall()
                    cols = [d[0] for d in result.description] if result.description else []
                    for row in rows:
                        d = dict(zip(cols, row))
                        if "Pesan" in d:
                            st.success(f"✓ {d['Pesan']} (ID baru: {d.get('id_pelanggan', '-')})")
                conn.commit()
                cursor.close()
            except mysql.connector.Error as e:
                st.error(f"X Gagal menambah pelanggan: {e.msg}")

st.divider()

# =================== FITUR 5 ===================
st.header("2) Cari Pelanggan (Nama / No HP)")

with st.form("form_cari_pelanggan"):
    keyword = st.text_input("Kata kunci", placeholder="contoh: Rina atau 0813")
    submit_cari = st.form_submit_button("Cari", type="primary")
    submit_cari = st.form_submit_button("Cari", type="primary")

    if submit_cari:
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.callproc("sp_cari_pelanggan", (keyword,))

            found_df = None
            found_msg = None
            for result in cursor.stored_results():
                rows = result.fetchall()
                if not rows:
                    continue
                cols = [d[0] for d in result.description] if result.description else []
                if "id_pelanggan" in cols:
                    found_df = pd.DataFrame(rows, columns=cols)
                elif "Pesan" in cols:
                    found_msg = rows[0][0]
            cursor.close()

            if found_df is not None:
                st.success(f"✓ Ditemukan {len(found_df)} pelanggan")
                st.dataframe(found_df, use_container_width=True, hide_index=True)
            elif found_msg:
                st.info(f"ℹ {found_msg}")
        except mysql.connector.Error as e:
            st.error(f"X Error: {e.msg}")

st.divider()

# =================== BONUS: Daftar Semua Pelanggan ===================
st.header("3) Daftar Semua Pelanggan")
df_all = run_query("""
    SELECT id_pelanggan, nama_pelanggan, no_hp_pelanggan, alamat_pelanggan
    FROM pelanggan
    ORDER BY nama_pelanggan
""")
st.dataframe(df_all, use_container_width=True, hide_index=True)
st.caption(f"Total: {len(df_all)} pelanggan")