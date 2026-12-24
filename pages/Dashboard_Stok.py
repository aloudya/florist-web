import pandas as pd
import streamlit as st
from database import run_query

st.title("Persediaan hari ini")
st.caption("Tangkai, pembungkus, dan pita yang siap dirangkai.")

df = run_query("SELECT * FROM v_stok_item ORDER BY stok_layak_jual")
menipis = run_query("SELECT * FROM v_stok_menipis ORDER BY total_stok")

for kolom in ["stok_layak_jual", "stok_kadaluarsa"]:
    df[kolom] = df[kolom].astype(int)
menipis["total_stok"] = menipis["total_stok"].astype(int)
df["kadaluarsa_terdekat"] = pd.to_datetime(df["kadaluarsa_terdekat"])

a, b, c = st.columns([1.4, 1, 1])
a.metric("Total SKU", len(df))
b.metric("Perlu restok", len(menipis))
c.metric("Stok kedaluwarsa", int(df["stok_kadaluarsa"].sum()))

kategori = st.pills("Kategori", ["Semua"] + sorted(df["kategori_item"].unique()), default="Semua")
cari = st.text_input("Cari nama item", placeholder="Contoh: mawar")


def saring(data):
    if kategori and kategori != "Semua":
        data = data[data["kategori_item"] == kategori]
    return data[data["nama_item"].str.contains(cari.strip(), case=False, regex=False)]


kolom_umum = {
    "id_item": st.column_config.NumberColumn("Kode", format="%d"),
    "nama_item": "Nama Item",
    "kategori_item": "Kategori",
}
semua, restok = st.tabs(["Semua Stok", "Perlu Restok"])

with semua:
    data = saring(df)
    if data.empty:
        st.info("Tidak ada item yang cocok.")
    else:
        st.dataframe(data, width="stretch", hide_index=True, column_config={
            **kolom_umum,
            "stok_layak_jual": "Stok Layak Jual",
            "stok_kadaluarsa": "Stok Kedaluwarsa",
            "kadaluarsa_terdekat": st.column_config.DateColumn("Kedaluwarsa Terdekat", format="DD MMM YYYY"),
        })

with restok:
    data = saring(menipis)
    if data.empty:
        st.info("Tidak ada item yang perlu restok.")
    else:
        st.dataframe(data, width="stretch", hide_index=True,
                     column_config={**kolom_umum, "total_stok": "Sisa Stok"})