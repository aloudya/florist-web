import mysql.connector
import streamlit as st
from database import run, call, tabel

st.title("🎨 Kelola Produksi")
if "pesan" in st.session_state:
    st.success(st.session_state.pop("pesan"))

df = run("SELECT * FROM v_pesanan_custom_aktif ORDER BY tgl_ambil_kirim")
tabel(df)

def form_status(judul, proc, data, opsi):
    st.subheader(judul)
    if data.empty:
        st.info("Tidak ada pesanan yang bisa diubah.")
        return
    info = {r.id_pesanan: f"#{r.id_pesanan} - {r.nama_pelanggan} ({r.status_pesanan})" for r in data.itertuples()}
    id_pesanan = st.selectbox("Pesanan", list(info), format_func=info.get, key=proc + "id")
    status = data.loc[data["id_pesanan"] == id_pesanan, "status_pesanan"].iloc[0]
    baru = st.selectbox("Status baru", opsi[status], key=proc + "status")
    if st.button("Update", key=proc):
        try:
            st.session_state["pesan"] = call(proc, (int(id_pesanan), baru))
            st.rerun()
        except mysql.connector.Error as e:
            st.error(e.msg)

form_status("Status Produksi", "sp_update_status_produksi",
            df[df["status_pesanan"] == "DIPROSES"], {"DIPROSES": ["SIAP"]})
form_status("Status Ambil / Kirim", "sp_update_status_ambil_kirim",
            df[df["status_pesanan"].isin(["SIAP", "DIKIRIM", "DIAMBIL"])],
            {"SIAP": ["DIKIRIM", "DIAMBIL"], "DIKIRIM": ["SELESAI"], "DIAMBIL": ["SELESAI"]})