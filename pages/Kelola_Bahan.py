import streamlit as st
import pandas as pd
from database import get_connection

st.set_page_config(page_title="Kelola Bahan", page_icon="🌷", layout="wide")

st.title("Kelola Bahan (Item)")

conn = get_connection()
if not conn:
    st.warning("⚠️ Koneksi ke database belum tersedia. Harap pastikan server MySQL sudah berjalan.")
    st.stop()
else:
    conn.close()

tab1, tab2, tab3 = st.tabs([
    "Katalog Bahan", 
    "Tambah Bahan Baru", 
    "Ubah Data Bahan"
])

with tab1:
    st.header("Katalog Bahan")
    try:
        conn = get_connection()
        if not conn:
            st.stop()
        cursor = conn.cursor(dictionary=True)
        
        # Search & Filter
        col_search, col_kat = st.columns([2, 1])
        with col_search:
            search_keyword = st.text_input("🔍 Cari Nama Bahan:", "")
        with col_kat:
            cursor.execute("SELECT id_kategori, kategori_item FROM kategori ORDER BY kategori_item")
            kategori_list = cursor.fetchall()
            kat_options = ["Semua Kategori"] + [k['kategori_item'] for k in kategori_list]
            selected_kat = st.selectbox("Filter Kategori:", kat_options)

        query = "SELECT * FROM v_katalog_bahan WHERE 1=1"
        params = []

        if search_keyword:
            query += " AND nama_item LIKE %s"
            params.append(f"%{search_keyword}%")
        
        if selected_kat != "Semua Kategori":
            query += " AND kategori = %s"
            params.append(selected_kat)

        query += " ORDER BY id_item ASC"
        
        cursor.execute(query, params)
        data = cursor.fetchall()

        if data:
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
            st.info(f"Total bahan ditemukan: **{len(df)}** item")
        else:
            st.warning("Tidak ada data bahan yang cocok.")

    except Exception as e:
        st.error(f"Terjadi kesalahan database: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

with tab2:
    st.header("Tambah Bahan Baru")
    st.write("Gunakan formulir di bawah ini untuk menambahkan bahan baku baru ke sistem.")

    try:
        conn = get_connection()
        if not conn:
            st.stop()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id_kategori, kategori_item FROM kategori ORDER BY id_kategori")
        kategori_options = cursor.fetchall()
        
        with st.form("form_tambah_bahan", clear_on_submit=True):
            nama_item = st.text_input("Nama Bahan / Item *", placeholder="Contoh: Mawar Kuning")
            
            kat_dict = {k['kategori_item']: k['id_kategori'] for k in kategori_options}
            kat_chosen = st.selectbox("Kategori Bahan *", list(kat_dict.keys()) if kat_dict else [])
            
            harga_satuan = st.number_input("Harga Satuan (Rp) *", min_value=1, step=1000, value=10000)
            catatan = st.text_area("Catatan / Keterangan (Opsional)", placeholder="Contoh: Bunga impor dari Malang")
            
            submit_btn = st.form_submit_button("Simpan Bahan Baru")

        if submit_btn:
            if not nama_item.strip():
                st.error("Gagal: Nama bahan tidak boleh kosong!")
            elif not kat_chosen:
                st.error("Gagal: Pilih kategori bahan!")
            else:
                id_kat = kat_dict[kat_chosen]
                cursor.callproc("sp_tambah_bahan", [nama_item.strip(), id_kat, harga_satuan, catatan.strip() if catatan else None])
                
                # Fetch output procedure
                for result in cursor.stored_results():
                    res = result.fetchone()
                    if res:
                        st.success(f"✅ {res.get('Pesan', 'Berhasil menambahkan bahan baru!')} (ID Item: {res.get('id_item')})")
                
                conn.commit()

    except Exception as e:
        st.error(f"Gagal menambahkan bahan: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

with tab3:
    st.header("Ubah Data Bahan")
    st.write("Perbarui harga satuan atau catatan bahan baku yang sudah ada.")

    try:
        conn = get_connection()
        if not conn:
            st.stop()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id_item, nama_item, harga_satuan, catatan FROM item ORDER BY nama_item")
        item_list = cursor.fetchall()

        if item_list:
            item_dict = {f"{i['id_item']} - {i['nama_item']} (Rp {i['harga_satuan']:,})": i for i in item_list}
            selected_item_label = st.selectbox("Pilih Bahan yang Akan Diubah:", list(item_dict.keys()))
            selected_item = item_dict[selected_item_label]

            with st.form("form_ubah_bahan"):
                st.info(f"Mengedit: **{selected_item['nama_item']}** (ID: {selected_item['id_item']})")
                harga_baru = st.number_input("Harga Satuan Baru (Rp):", min_value=1, value=int(selected_item['harga_satuan']), step=1000)
                catatan_baru = st.text_area("Catatan Baru:", value=selected_item['catatan'] or "")
                
                update_btn = st.form_submit_button("Update Data Bahan")

            if update_btn:
                cursor.callproc("sp_ubah_data_bahan", [selected_item['id_item'], harga_baru, catatan_baru.strip() if catatan_baru else None])
                for result in cursor.stored_results():
                    res = result.fetchone()
                    if res:
                        st.success(f"✅ {res.get('Pesan', 'Berhasil mengubah data bahan.')}")
                conn.commit()

    except Exception as e:
        st.error(f"Gagal memperbarui data bahan: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()
