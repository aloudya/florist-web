# pages/8_Kasir_Retail.py
import streamlit as st
import mysql.connector
import pandas as pd
from database import call_procedure_with_results, run_query, render_struk

st.set_page_config(page_title="Kasir Retail", layout="wide")
st.title("Pesanan Retail")
st.caption("Buat pesanan retail dan catat pembayaran")

# ===== MASTER DATA =====
df_pelanggan = run_query("SELECT id_pelanggan, nama_pelanggan, no_hp_pelanggan FROM pelanggan ORDER BY nama_pelanggan")
df_user = run_query("""
    SELECT u.id_user, u.nama, r.nama_role
    FROM users u JOIN role r ON u.id_role = r.id_role
    WHERE r.nama_role IN ('Kasir','Florist','Admin')
""")
df_item = run_query("SELECT id_item, nama_item, harga_satuan FROM item ORDER BY nama_item")

# ===== TAMPILKAN STRUK TERAKHIR (jika ada) =====
if "last_struk_retail" in st.session_state:
    st.success("✓ Transaksi terakhir berhasil disimpan!")
    st.markdown("## Struk Transaksi")
    render_struk(st.session_state["last_struk_retail"])
    if st.button("Tutup Struk"):
        del st.session_state["last_struk_retail"]
        st.rerun()
    st.divider()

# ===== FORM HEADER =====
st.subheader("1) Data Pelanggan & Kasir")

col1, col2 = st.columns([1.4, 1])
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

col3, col4 = st.columns([1.4, 1])
with col3:
    ongkir = st.number_input("Ongkir (Rp)", min_value=0, value=0, step=1000)
with col4:
    diskon = st.number_input("Diskon (Rp)", min_value=0, value=0, step=1000)

# ===== KERANJANG =====
st.subheader("2) Pilih Item yang Dibeli")

if "keranjang" not in st.session_state:
    st.session_state.keranjang = []

with st.form("form_tambah_item", clear_on_submit=True):
    col_a, col_b, col_c = st.columns([3, 1, 1])
    with col_a:
        item_pilihan = st.selectbox(
            "Pilih Item",
            options=df_item["id_item"].tolist(),
            format_func=lambda x: f"{df_item[df_item['id_item']==x]['nama_item'].values[0]} — Rp {int(df_item[df_item['id_item']==x]['harga_satuan'].values[0]):,}"
        )
    with col_b:
        qty = st.number_input("Qty", min_value=1, value=1, step=1)
    with col_c:
        st.write("")
        st.write("")
        tambah = st.form_submit_button("+ Tambah")

    if tambah:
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
            st.success(f"✓ {nama} x{qty} ditambahkan ke keranjang.")

# ===== TAMPILKAN KERANJANG =====
st.subheader("3) Keranjang Belanja")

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
    total_bayar = subtotal + int(ongkir) - int(diskon)

    col_t1, col_t2, col_t3 = st.columns([1.4, 1, 1])
    col_t1.metric("Subtotal", f"Rp {subtotal:,}")
    col_t2.metric("Ongkir − Diskon", f"Rp {int(ongkir) - int(diskon):,}")
    col_t3.metric("TOTAL BAYAR", f"Rp {total_bayar:,}")

    if total_bayar < 0:
        st.error(f"! Diskon (Rp {int(diskon):,}) melebihi subtotal + ongkir (Rp {subtotal + int(ongkir):,}). Total bayar tidak boleh negatif!")

    if st.button("Kosongkan Keranjang"):
        st.session_state.keranjang = []
        st.rerun()

    # ===== SIMPAN TRANSAKSI =====
    st.subheader("4) Simpan Transaksi")

    if st.button("✓ Simpan Transaksi", type="primary"):
        if total_bayar < 0:
            st.error(f"X Diskon melebihi total belanja! Total saat ini: Rp {total_bayar:,}")
        else:
            items_str = ",".join([f"{k['id_item']}:{k['qty']}" for k in st.session_state.keranjang])
            st.code(f"p_items = '{items_str}'", language="text")

            try:
                results = call_procedure_with_results("sp_buat_transaksi_retail", (
                    int(pelanggan_pilihan),
                    int(user_pilihan),
                    float(ongkir),
                    float(diskon),
                    items_str
                ))

                # Simpan struk ke session_state agar tetap tampil setelah rerun
                st.session_state["last_struk_retail"] = results

                # Bersihkan keranjang & rerun untuk refresh tampilan
                st.session_state.keranjang = []
                st.rerun()

            except mysql.connector.Error as e:
                st.error(f"X Gagal menyimpan transaksi: {e.msg}")