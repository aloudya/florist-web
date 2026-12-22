import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date, timedelta
from database import get_connection, run_query

st.set_page_config(page_title="Pesanan Custom", page_icon="🎁", layout="wide")
st.title("🎁 Pesanan Custom")
st.caption("Fitur 17 & 18 — Buat pesanan custom dan catat DP/pelunasan")

# ===== MASTER DATA =====
df_pelanggan = run_query("SELECT id_pelanggan, nama_pelanggan FROM pelanggan ORDER BY nama_pelanggan")
df_user = run_query("""
    SELECT u.id_user, u.nama, r.nama_role
    FROM users u JOIN role r ON u.id_role = r.id_role
    WHERE r.nama_role IN ('Kasir', 'Florist', 'Admin')
    ORDER BY u.nama
""")
df_resep = run_query("SELECT id_resep, nama_resep, tema, harga_jual FROM resep ORDER BY nama_resep")

# =================== FITUR 17 ===================
st.header("🎁 Buat Pesanan Custom Baru (Fitur 17)")

if "keranjang_custom" not in st.session_state:
    st.session_state.keranjang_custom = []

col1, col2 = st.columns(2)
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

col3, col4, col5 = st.columns(3)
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

    submit_add = st.form_submit_button("➕ Tambah Resep")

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
            st.success(f"✅ {nama} x{qty} ditambahkan.")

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

    col_btn1, col_btn2 = st.columns([1, 3])
    with col_btn1:
        if st.button("🗑️ Kosongkan", use_container_width=True, key="clear_custom"):
            st.session_state.keranjang_custom = []
            st.rerun()
    with col_btn2:
        if st.button("💾 Simpan Pesanan Custom", type="primary", use_container_width=True, key="save_custom"):
            items_str = ",".join([f"{k['id_resep']}:{k['qty']}" for k in st.session_state.keranjang_custom])
            st.code(f"p_items = '{items_str}'", language="text")
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.callproc("sp_buat_pesanan_custom", (
                    int(pelanggan_id), int(user_id), items_str, kartu or None,
                    int(ongkir), int(diskon), tgl_ambil
                ))
                results = []
                for result in cursor.stored_results():
                    rows = result.fetchall()
                    cols = [d[0] for d in result.description] if result.description else []
                    results.append((cols, rows))
                conn.commit()
                cursor.close()

                st.success("✅ Pesanan custom berhasil disimpan!")
                st.session_state.keranjang_custom = []

                for cols, rows in results:
                    if not rows:
                        continue
                    if len(cols) == 1 and len(rows) == 1:
                        st.markdown(f"### {rows[0][0]}")
                    else:
                        df_r = pd.DataFrame(rows, columns=cols)
                        st.dataframe(df_r, use_container_width=True, hide_index=True)
            except mysql.connector.Error as e:
                st.error(f"❌ Gagal: {e.msg}")
else:
    st.info("Keranjang resep masih kosong.")

st.divider()

# =================== FITUR 18 ===================
st.header("💳 Catat DP / Pelunasan (Fitur 18)")

try:
    df_belum = run_query("""
        SELECT id_pesanan, nama_pelanggan, total_bayar, total_dibayar, sisa_tagihan, status_bayar
        FROM v_pembayaran_pesanan
        WHERE status_bayar IN ('BELUM BAYAR', 'DP')
        ORDER BY id_pesanan
    """)

    if df_belum.empty:
        st.success("✅ Semua pesanan custom sudah LUNAS. Tidak ada yang perlu dibayar.")
    else:
        st.dataframe(df_belum, use_container_width=True, hide_index=True)

        with st.form("form_pembayaran"):
            pesanan_id = st.selectbox(
                "Pilih Pesanan",
                options=df_belum["id_pesanan"].tolist(),
                format_func=lambda x: f"#{x} — {df_belum.loc[df_belum['id_pesanan']==x, 'nama_pelanggan'].values[0]} (sisa Rp {int(df_belum.loc[df_belum['id_pesanan']==x, 'sisa_tagihan'].values[0]):,})"
            )
            nominal = st.number_input("Nominal Pembayaran (Rp)", min_value=1000, value=100000, step=10000)
            submit_bayar = st.form_submit_button("💳 Catat Pembayaran", type="primary")

            if submit_bayar:
                try:
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.callproc("sp_pembayaran_pesanan", (int(pesanan_id), float(nominal)))
                    results = []
                    for result in cursor.stored_results():
                        rows = result.fetchall()
                        cols = [d[0] for d in result.description] if result.description else []
                        results.append((cols, rows))
                    conn.commit()
                    cursor.close()

                    st.success("✅ Pembayaran berhasil dicatat!")
                    for cols, rows in results:
                        if not rows:
                            continue
                        if len(cols) == 1 and len(rows) == 1:
                            st.markdown(f"### {rows[0][0]}")
                        else:
                            df_r = pd.DataFrame(rows, columns=cols)
                            st.dataframe(df_r, use_container_width=True, hide_index=True)
                except mysql.connector.Error as e:
                    st.error(f"❌ Gagal: {e.msg}")
except mysql.connector.Error as e:
    st.error(f"❌ Error: {e.msg}")

st.divider()

st.header("📊 Status Pembayaran Semua Pesanan Custom")
df_all_pay = run_query("""
    SELECT id_pesanan, nama_pelanggan, total_bayar, total_dibayar, sisa_tagihan, status_bayar
    FROM v_pembayaran_pesanan
    ORDER BY id_pesanan DESC
""")
st.dataframe(df_all_pay, use_container_width=True, hide_index=True)