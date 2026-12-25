# pages/9_Pesanan_Custom.py
import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date, timedelta
from database import call_procedure_with_results, run_query, render_struk

st.set_page_config(page_title="Pesanan Custom", layout="wide")
st.title("Pesanan Custom")
st.caption("Buat pesanan custom dan catat DP/pelunasan")

# ===== MASTER DATA =====
df_pelanggan = run_query("SELECT id_pelanggan, nama_pelanggan FROM pelanggan ORDER BY nama_pelanggan")
df_user = run_query("""
    SELECT u.id_user, u.nama, r.nama_role
    FROM users u JOIN role r ON u.id_role = r.id_role
    WHERE r.nama_role IN ('Kasir', 'Florist', 'Admin')
    ORDER BY u.nama
""")
df_resep = run_query("SELECT id_resep, nama_resep, tema, harga_jual FROM resep ORDER BY nama_resep")

# ===== TAMPILKAN STRUK TERAKHIR (jika ada) =====
if "last_struk_custom" in st.session_state:
    st.success("✓ Pesanan custom terakhir berhasil disimpan!")
    st.markdown("## Nota Pesanan Custom")
    render_struk(st.session_state["last_struk_custom"])
    if st.button("Tutup Nota"):
        del st.session_state["last_struk_custom"]
        st.rerun()
    st.divider()

if "last_struk_pembayaran" in st.session_state:
    st.success("✓ Pembayaran terakhir berhasil dicatat!")
    st.markdown("## Struk Pembayaran")
    render_struk(st.session_state["last_struk_pembayaran"])
    if st.button("Tutup Struk Pembayaran"):
        del st.session_state["last_struk_pembayaran"]
        st.rerun()
    st.divider()

# =================== FITUR 17 ===================
st.header("1) Buat Pesanan Custom Baru")

if "keranjang_custom" not in st.session_state:
    st.session_state.keranjang_custom = []

col1, col2 = st.columns([1.4, 1])
with col1:
    pelanggan_id = st.selectbox(
        "Pelanggan",
        options=df_pelanggan["id_pelanggan"].tolist(),
        format_func=lambda x: f"#{x} — {df_pelanggan.loc[df_pelanggan['id_pelanggan']==x, 'nama_pelanggan'].values[0]}",
        key="pelanggan_custom"
    )
with col2:
    user_id = st.selectbox(
        "Kasir",
        options=df_user["id_user"].tolist(),
        format_func=lambda x: f"{df_user.loc[df_user['id_user']==x, 'nama'].values[0]} ({df_user.loc[df_user['id_user']==x, 'nama_role'].values[0]})",
        key="user_custom"
    )

col3, col4, col5 = st.columns([1.4, 1, 1])
with col3:
    kartu = st.text_input("Kartu Ucapan", placeholder="contoh: Happy Anniversary", key="kartu_custom")
with col4:
    ongkir = st.number_input("Ongkir (Rp)", min_value=0, value=0, step=1000, key="ongkir_custom")
with col5:
    diskon = st.number_input("Diskon (Rp)", min_value=0, value=0, step=1000, key="diskon_custom")

tgl_ambil = st.date_input(
    "Tanggal Ambil/Kirim",
    value=date.today() + timedelta(days=3),
    min_value=date.today(),
    key="tgl_ambil_custom"
)

st.markdown("**Tambah Resep Bouquet:**")

with st.form("form_tambah_resep_custom", clear_on_submit=True):
    col_a, col_b = st.columns([3, 1])
    with col_a:
        resep_id = st.selectbox(
            "Resep",
            options=df_resep["id_resep"].tolist(),
            format_func=lambda x: f"{df_resep.loc[df_resep['id_resep']==x, 'nama_resep'].values[0]} — Rp {int(df_resep.loc[df_resep['id_resep']==x, 'harga_jual'].values[0]):,}"
        )
    with col_b:
        qty = st.number_input("Qty Bouquet", min_value=1, value=1, step=1)

    submit_add = st.form_submit_button("+ Tambah Resep")

    if submit_add:
        existing = next((k for k in st.session_state.keranjang_custom if k["id_resep"] == resep_id), None)
        if existing:
            existing["qty"] += qty
            st.success(f"Qty {existing['nama_resep']} ditambah. Total: {existing['qty']}")
        else:
            nama = df_resep.loc[df_resep['id_resep']==resep_id, 'nama_resep'].values[0]
            harga = int(df_resep.loc[df_resep['id_resep']==resep_id, 'harga_jual'].values[0])
            st.session_state.keranjang_custom.append({
                "id_resep": resep_id,
                "nama_resep": nama,
                "qty": qty,
                "harga": harga
            })
            st.success(f"✓ {nama} x{qty} ditambahkan.")

if st.session_state.keranjang_custom:
    df_k = pd.DataFrame(st.session_state.keranjang_custom)
    df_k["subtotal"] = df_k["qty"] * df_k["harga"]

    st.markdown("**Keranjang Resep:**")
    st.dataframe(
        df_k[["nama_resep", "qty", "harga", "subtotal"]],
        use_container_width=True,
        hide_index=True
    )

    subtotal = int(df_k["subtotal"].sum())
    total_bayar = subtotal + int(ongkir) - int(diskon)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Subtotal", f"Rp {subtotal:,}")
    c2.metric("Ongkir", f"Rp {int(ongkir):,}")
    c3.metric("Diskon", f"Rp {int(diskon):,}")
    c4.metric("TOTAL", f"Rp {total_bayar:,}")

    if total_bayar < 0:
        st.error(f"! Diskon melebihi subtotal + ongkir. Total: Rp {total_bayar:,}")

    col_btn1, col_btn2 = st.columns([1, 3])
    with col_btn1:
        if st.button("Kosongkan", use_container_width=True, key="clear_custom"):
            st.session_state.keranjang_custom = []
            st.rerun()
    with col_btn2:
        if st.button("Simpan Pesanan Custom", type="primary", use_container_width=True, key="save_custom"):
            if total_bayar < 0:
                st.error(f"X Diskon melebihi total belanja! Total: Rp {total_bayar:,}")
            else:
                items_str = ",".join([f"{k['id_resep']}:{k['qty']}" for k in st.session_state.keranjang_custom])
                st.code(f"p_items = '{items_str}'", language="text")

                try:
                    results = call_procedure_with_results("sp_buat_pesanan_custom", (
                        int(pelanggan_id), int(user_id), items_str, kartu or None,
                        float(ongkir), float(diskon), tgl_ambil
                    ))

                    # Simpan struk ke session_state agar tetap tampil setelah rerun
                    st.session_state["last_struk_custom"] = results
                    st.session_state.keranjang_custom = []
                    st.rerun()

                except mysql.connector.Error as e:
                    st.error(f"X Gagal: {e.msg}")
else:
    st.info("Keranjang resep masih kosong.")

# =================== FITUR 18 ===================
st.header("2) Catat DP / Pelunasan")

try:
    df_belum = run_query("""
        SELECT id_pesanan, nama_pelanggan, total_bayar, total_dibayar, sisa_tagihan, status_bayar
        FROM v_pembayaran_pesanan
        WHERE status_bayar IN ('BELUM BAYAR', 'DP')
        ORDER BY id_pesanan
    """)

    if df_belum.empty:
        st.success("✓ Semua pesanan custom sudah LUNAS. Tidak ada yang perlu dibayar.")
    else:
        st.dataframe(df_belum, use_container_width=True, hide_index=True)

        with st.form("form_pembayaran"):
            pesanan_id = st.selectbox(
                "Pilih Pesanan",
                options=df_belum["id_pesanan"].tolist(),
                format_func=lambda x: f"#{x} — {df_belum.loc[df_belum['id_pesanan']==x, 'nama_pelanggan'].values[0]} (sisa Rp {int(df_belum.loc[df_belum['id_pesanan']==x, 'sisa_tagihan'].values[0]):,})"
            )
            nominal = st.number_input("Nominal Pembayaran (Rp)", min_value=1000, value=100000, step=10000)
            submit_bayar = st.form_submit_button("Catat Pembayaran", type="primary")

            if submit_bayar:
                try:
                    results = call_procedure_with_results("sp_pembayaran_pesanan", (
                        int(pesanan_id), float(nominal)
                    ))

                    # Simpan struk ke session_state
                    st.session_state["last_struk_pembayaran"] = results
                    st.rerun()

                except mysql.connector.Error as e:
                    st.error(f"X {e.msg}")
except mysql.connector.Error as e:
    st.error(f"X Error: {e.msg}")

st.header("3) Status Pembayaran Semua Pesanan Custom")
df_all_pay = run_query("""
    SELECT id_pesanan, nama_pelanggan, total_bayar, total_dibayar, sisa_tagihan, status_bayar
    FROM v_pembayaran_pesanan
    ORDER BY id_pesanan DESC
""")
st.dataframe(df_all_pay, use_container_width=True, hide_index=True)