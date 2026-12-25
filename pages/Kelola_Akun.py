import re
import mysql.connector
import streamlit as st
from database import CONFIG, run, call, tabel

st.title("Kelola Akun")
tambah, daftar, dcl = st.tabs(["Tambah Akun", "Daftar Akun", "Hak Akses (DCL)"])

with tambah:
    with st.form("akun"):
        nama = st.text_input("Nama", max_chars=100)
        role = st.selectbox("Role", run("SELECT nama_role FROM role")["nama_role"])
        no_hp = st.text_input("No HP", max_chars=15)
        username = st.text_input("Username", max_chars=30)
        password = st.text_input("Password (min. 8)", type="password", max_chars=100)
        catatan = st.text_input("Catatan", max_chars=255)
        if st.form_submit_button("Simpan"):
            if not nama.strip() or not no_hp.strip():
                st.warning("Nama dan No HP wajib diisi.")
            else:
                try:
                    st.success(call("sp_tambah_akun", (nama, role, no_hp, username, password, catatan or None)))
                except mysql.connector.Error as e:
                    st.error(e.msg)

with daftar:
    st.caption("Hanya akun-akun di bawah ini yang bisa login ke aplikasi.")
    tabel(run(
        "SELECT u.id_user, u.nama, r.nama_role AS role, u.username, u.no_hp, u.catatan "
        "FROM users u JOIN role r ON r.id_role = u.id_role ORDER BY u.id_user"
    ))

with dcl:
    st.caption("Mengatur hak user MySQL (bukan akun di tabel users).")
    user = st.text_input("User MySQL", placeholder="florist")
    host = st.selectbox("Host", ["localhost", "%"])
    objek = st.selectbox("Objek", [r[0] for r in run("SHOW FULL TABLES").values] )
    hak = st.multiselect("Hak", ["SELECT", "INSERT", "UPDATE", "DELETE"])
    c1, c2, c3 = st.columns([1.4, 1, 1])
    grant, revoke, lihat = c1.button("GRANT"), c2.button("REVOKE"), c3.button("Lihat hak")

    if grant or revoke or lihat:
        # DCL tidak bisa pakai placeholder untuk nama, jadi divalidasi dulu
        if not re.fullmatch(r"[A-Za-z0-9_]{1,32}", user):
            st.warning("Isi nama user (huruf, angka, _).")
        elif (grant or revoke) and not hak:
            st.warning("Pilih minimal satu hak.")
        else:
            akun = f"'{user}'@'{host}'"
            try:
                if lihat:
                    tabel(run(f"SHOW GRANTS FOR {akun}"))
                else:
                    aksi, arah = ("GRANT", "TO") if grant else ("REVOKE", "FROM")
                    sql = f"{aksi} {', '.join(hak)} ON `{CONFIG['database']}`.`{objek}` {arah} {akun}"
                    run(sql)
                    st.success(f"Berhasil: {sql}")
            except mysql.connector.Error as e:
                st.error(e.msg)