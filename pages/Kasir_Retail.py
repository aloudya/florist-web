# pages/1_Kasir_Retail.py
import streamlit as st
import mysql.connector
import pandas as pd
from database import get_connection, run_query

st.set_page_config(page_title="Kasir Retail", page_icon="🛒", layout="wide")
st.title("🛒 Kasir — Transaksi Retail")

# ==========================================
# 1. Ambil data master (pelanggan, user, item)
# ==========================================
df_pelanggan = run_query("SELECT id_pelanggan, nama_pelanggan, no_hp_pelanggan FROM pelanggan ORDER BY nama_pelanggan")
df_user = run_query("SELECT u.id_user, u.nama, r.nama_role FROM users u JOIN role r ON u.id_role = r.id_role WHERE r.nama_role IN ('Kasir','Florist','Admin')")
df_item = run_query("SELECT id_item, nama_item, harga_satuan FROM item ORDER BY nama_item")

# ==========================================
# 2. Form header transaksi
# ==========================================
st.subheader("1️⃣ Data Pelanggan & Kasir")

col1, col2 = st.columns(2)

with col1:
    pelanggan_pilihan = st.selectbox(
        "Pilih Pelanggan",
        options=df_pelanggan["id_pelanggan"].tolist(),
        format_func=lambda x: f"{df_pelanggan[df_pelanggan['id_pelanggan']==x]['nama_pelanggan'].values[0]} (HP: {df_pelanggan[df_pelanggan['id_pelanggan']==x]['no_hp_pelanggan'].values[0]})"
    )

with col2:
    user_pilihan = st.selectbox(
        "Kasir yang Melayani",
        options=df_user["id_user"].tolist(),
        format_func=lambda x: f"{df_user[df_user['id_user']==x]['nama'].values[0]} ({df_user[df_user['id_user']==x]['nama_role'].values[0]})"
    )

col3, col4 = st.columns(2)
with col3:
    ongkir = st.number_input("Ongkir (Rp)", min_value=0, value=0, step=1000)
with col4:
    diskon = st.number_input("Diskon (Rp)", min_value=0, value=0, step=1000)

# ==========================================
# 3. Pilih item (multiple items)
# ==========================================
st.subheader("2️⃣ Pilih Item yang Dibeli")

# Inisialisasi keranjang di session_state
if "keranjang" not in st.session_state:
    st.session_state.keranjang = []   # list of dict: {id_item, nama_item, qty, harga}

# Form tambah item ke keranjang
with st.form("form_tambah_item"):
    col_a, col_b, col_c = st.columns([3, 1, 1])
    with col_a:
        item_pilihan = st.selectbox(
            "Pilih Item",
            options=df_item["id_item"].tolist(),
            format_func=lambda x: f"{df_item[df_item['id_item']==x]['nama_item'].values[0]} — Rp {df_item[df_item['id_item']==x]['harga_satuan'].values[0]:,}"
        )
    with col_b:
        qty = st.number_input("Qty", min_value=1, value=1, step=1)
    with col_c:
        st.write("")
        st.write("")
        tambah = st.form_submit_button("➕ Tambah")

    if tambah:
        # Cek apakah item sudah ada di keranjang
        existing = next((k for k in st.session_state.keranjang if k["id_item"] == item_pilihan), None)
        if existing:
            existing["qty"] += qty
            st.success(f"Qty {existing['nama_item']} ditambah. Total: {existing['qty']}")
        else:
            nama = df_item[df_item["id_item"] == item_pilihan]["nama_item"].values[0]
            harga = int(df_item[df_item["id_item"] == item_pilihan]["harga_satuan"].values[0])
            st.session_state.keranjang.append({
                "id_item": item_pilihan,
                "nama_item": nama,
                "qty": qty,
                "harga": harga
            })
            st.success(f"✅ {nama} x{qty} ditambahkan ke keranjang.")

# ==========================================
# 4. Tampilkan keranjang & total
# ==========================================
st.subheader("3️⃣ Keranjang Belanja")

if not st.session_state.keranjang:
    st.info("Keranjang kosong. Pilih item di atas lalu klik Tambah.")
else:
    df_keranjang = pd.DataFrame(st.session_state.keranjang)
    df_keranjang["subtotal"] = df_keranjang["qty"] * df_keranjang["harga"]

    st.dataframe(
        df_keranjang[["nama_item", "qty", "harga", "subtotal"]],
        use_container_width=True,
        hide_index=True
    )

    subtotal = int(df_keranjang["subtotal"].sum())
    total_bayar = subtotal + ongkir - diskon

    col_t1, col_t2, col_t3 = st.columns(3)
    col_t1.metric("Subtotal", f"Rp {subtotal:,}")
    col_t2.metric("Ongkir − Diskon", f"Rp {ongkir - diskon:,}")
    col_t3.metric("TOTAL BAYAR", f"Rp {total_bayar:,}")

    # Tombol hapus keranjang
    if st.button("🗑️ Kosongkan Keranjang"):
        st.session_state.keranjang = []
        st.rerun()

    # ==========================================
    # 5. Bangun string delimiter & panggil SP
    # ==========================================
    st.subheader("4️⃣ Simpan Transaksi")

    if st.button("💾 Simpan Transaksi", type="primary"):
        # Bangun string delimiter 'id:qty,id:qty'
        items_str = ",".join([f"{k['id_item']}:{k['qty']}" for k in st.session_state.keranjang])
        st.code(f"p_items = '{items_str}'", language="text")

        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Panggil stored procedure
            cursor.callproc("sp_buat_transaksi_retail", (
                int(pelanggan_pilihan),
                int(user_pilihan),
                ongkir,
                diskon,
                items_str
            ))

            # Ambil semua result set dari SP
            results = []
            for result in cursor.stored_results():
                results.append(result.fetchall())

            conn.commit()
            cursor.close()

            st.success("✅ Transaksi berhasil disimpan!")

            # Tampilkan struk dari result set SP
            for i, res in enumerate(results):
                if res:
                    if i == 0:
                        st.markdown("### 📋 Struk Transaksi")
                    df_res = pd.DataFrame(res, columns=[d[0] for d in cursor.description] if False else None)
                    st.write(res)

            # Bersihkan keranjang setelah sukses
            st.session_state.keranjang = []

        except mysql.connector.Error as e:
            st.error(f"❌ Gagal menyimpan transaksi: {e}")