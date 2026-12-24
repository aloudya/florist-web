from datetime import date, timedelta

import mysql.connector
import streamlit as st
from database import run, call, tabel

st.title("📦 Kelola Stok")
if "pesan" in st.session_state:
    st.success(st.session_state.pop("pesan"))

tambah, layu, menipis, semua = st.tabs(["Tambah Stok", "Hampir Layu", "Stok Menipis", "Semua Stok"])

with tambah:
    item = run("SELECT id_item, nama_item, id_kategori FROM item ORDER BY id_kategori, nama_item")
    nama = dict(zip(item["id_item"].tolist(), item["nama_item"]))
    kategori = dict(zip(item["id_item"].tolist(), item["id_kategori"].tolist()))

    id_item = st.selectbox("Item", list(nama), format_func=nama.get)
    # perkiraan masa simpan (hari): 1=Bunga, 2=Wrapping, 3=Aksesoris
    masa_simpan = {1: 7, 2: 60, 3: 180}.get(kategori.get(id_item), 7)

    with st.form("form_tambah_stok", clear_on_submit=True):
        qty = st.number_input("Jumlah masuk", min_value=1, value=10, step=1)
        tgl_masuk = st.date_input("Tanggal masuk", value=date.today(), max_value=date.today())
        tgl_exp = st.date_input("Tanggal kadaluarsa",
                                value=date.today() + timedelta(days=masa_simpan),
                                min_value=date.today(), key=f"exp_{id_item}")
        catatan = st.text_input("Catatan (opsional)", max_chars=255)
        simpan = st.form_submit_button("Tambah Stok")

    if simpan:
        try:
            hasil = call("sp_tambah_stok", (id_item, int(qty), tgl_masuk, tgl_exp,
                                            catatan.strip() or None))
            st.session_state["pesan"] = hasil[0][1][0][0]
            st.rerun()
        except mysql.connector.Error as e:
            st.error(e.msg)

with layu:
    df = run("SELECT * FROM v_stok_masuk_hampir_layu ORDER BY sisa_hari")
    st.dataframe(df, use_container_width=True, hide_index=True)
    pilih = st.multiselect("Kondisi", ["kadaluarsa", "hampir layu", "aman"], default=["kadaluarsa", "hampir layu"])
    tabel(df[df["kondisi"].isin(pilih) & (df["qty"] > 0)])

with menipis:
    st.caption("Item dengan stok layak jual di bawah 20.")
    tabel(run("SELECT * FROM v_stok_menipis ORDER BY total_stok"))

with semua:
    cari = st.text_input("Cari nama item")
    tabel(run("SELECT * FROM v_stok_item WHERE nama_item LIKE %s ORDER BY nama_item", (f"%{cari}%",)))