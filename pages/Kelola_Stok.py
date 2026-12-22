import streamlit as st
from database import run, tabel

st.title("📦 Kelola Stok")
layu, menipis, semua = st.tabs(["Hampir Layu", "Stok Menipis", "Semua Stok"])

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