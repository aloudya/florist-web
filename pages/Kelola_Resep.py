import streamlit as st
import pandas as pd
from database import get_connection

st.set_page_config(page_title="Kelola Resep", page_icon="💐", layout="wide")

st.title("Kelola Resep Bouquet")

conn = get_connection()
if not conn:
    st.warning("⚠️ Koneksi ke database belum tersedia. Harap pastikan server MySQL sudah berjalan.")
    st.stop()
else:
    conn.close()

tab1, tab2, tab3 = st.tabs([
    "Katalog & Komposisi Resep", 
    "Tambah Resep Baru", 
    "Tambah Bahan ke Resep"
])

with tab1:
    st.header("Katalog & Komposisi Resep")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        if not conn:
            st.stop()

        cursor.execute("SELECT * FROM v_resep_komposisi")
        data = cursor.fetchall()

        if data:
            df = pd.DataFrame(data)
            
            # Filter Resep
            resep_names = ["Semua Resep"] + list(df['nama_resep'].unique())
            sel_resep = st.selectbox("Filter Resep Bouquet:", resep_names)

            if sel_resep != "Semua Resep":
                df_filtered = df[df['nama_resep'] == sel_resep]
            else:
                df_filtered = df

            st.dataframe(df_filtered, use_container_width=True)

            # Ringkasan Modal & Margin Per Resep
            st.subheader("Ringkasan Profitabilitas Resep")
            summary_df = df_filtered.groupby(['id_resep', 'nama_resep', 'tema', 'ukuran', 'harga_jual', 'total_modal_resep', 'margin_resep']).size().reset_index().drop(columns=[0])
            st.dataframe(summary_df, use_container_width=True)
        else:
            st.warning("Belum ada data komposisi resep.")

    except Exception as e:
        st.error(f"Terjadi kesalahan database: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# -------------------------------------------------------------
# TAB 2: Fitur 12 — Tambah Resep Baru (sp_tambah_resep)
# -------------------------------------------------------------
with tab2:
    st.header("Tambah Resep Baru")
    st.write("Buat master resep bouquet baru.")

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        if not conn:
            st.stop()

        with st.form("form_tambah_resep", clear_on_submit=True):
            nama_resep = st.text_input("Nama Resep Bouquet *", placeholder="Contoh: Bouquet Wisuda Elegant")
            tema = st.text_input("Tema Resep *", placeholder="Contoh: Romantic / Birthday / Graduation")
            ukuran = st.selectbox("Ukuran Bouquet *", ["S", "M", "L"])
            harga_jual = st.number_input("Harga Jual (Rp) *", min_value=1, step=5000, value=150000)
            catatan = st.text_area("Catatan / Deskripsi (Opsional)", placeholder="Contoh: Pakai kertas kraft dan pita warna pink")

            submit_resep = st.form_submit_button("Simpan Master Resep")

        if submit_resep:
            if not nama_resep.strip():
                st.error("Gagal: Nama resep tidak boleh kosong!")
            elif not tema.strip():
                st.error("Gagal: Tema resep tidak boleh kosong!")
            else:
                cursor.callproc("sp_tambah_resep", [
                    nama_resep.strip(), 
                    tema.strip(), 
                    ukuran, 
                    harga_jual, 
                    catatan.strip() if catatan else None
                ])
                for result in cursor.stored_results():
                    res = result.fetchone()
                    if res:
                        st.success(f"✓ {res.get('Pesan', 'Berhasil menambahkan resep.')} (ID Resep: {res.get('id_resep')})")
                conn.commit()

    except Exception as e:
        st.error(f"Gagal menambahkan resep: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# -------------------------------------------------------------
# TAB 3: Fitur 13 — Tambah Bahan ke Resep (sp_tambah_bahan_resep)
# -------------------------------------------------------------
with tab3:
    st.header("Tambah Bahan ke Komposisi Resep")
    st.write("Tambahkan item/bahan baku beserta jumlahnya ke dalam resep bouquet.")

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        if not conn:
            st.stop()

        # Get Resep List
        cursor.execute("SELECT id_resep, nama_resep, tema, ukuran FROM resep ORDER BY nama_resep")
        resep_list = cursor.fetchall()

        # Get Item List
        cursor.execute("SELECT id_item, nama_item, harga_satuan FROM item ORDER BY nama_item")
        item_list = cursor.fetchall()

        if resep_list and item_list:
            resep_dict = {f"{r['id_resep']} - {r['nama_resep']} ({r['ukuran']})": r['id_resep'] for r in resep_list}
            item_dict = {f"{i['id_item']} - {i['nama_item']} (Rp {i['harga_satuan']:,})": i['id_item'] for i in item_list}

            with st.form("form_tambah_bahan_resep", clear_on_submit=True):
                sel_resep_label = st.selectbox("Pilih Resep Bouquet *", list(resep_dict.keys()))
                sel_item_label = st.selectbox("Pilih Bahan Baku / Item *", list(item_dict.keys()))
                qty = st.number_input("Jumlah Pakai (Qty) *", min_value=1, step=1, value=1)

                btn_add_komposisi = st.form_submit_button("Tambahkan Bahan ke Resep")

            if btn_add_komposisi:
                id_resep = resep_dict[sel_resep_label]
                id_item = item_dict[sel_item_label]

                cursor.callproc("sp_tambah_bahan_resep", [id_resep, id_item, qty])
                for result in cursor.stored_results():
                    res = result.fetchone()
                    if res:
                        st.success(f"✓ {res.get('Pesan', 'Berhasil menambahkan bahan ke resep.')}")
                conn.commit()
        else:
            st.warning("Pastikan data Resep dan Item bahan baku sudah tersedia terlebih dahulu.")

    except Exception as e:
        st.error(f"Gagal menambahkan bahan ke resep: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()
