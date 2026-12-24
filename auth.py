# auth.py
"""Login berbasis akun yang terdaftar di tabel `users` (stored procedure sp_login)."""
import mysql.connector
import streamlit as st
from database import call, run_query


def akun_terdaftar():
    """Daftar akun yang boleh login: username + nama yang ada di tabel users."""
    return run_query(
        "SELECT u.username, u.nama, r.nama_role AS role "
        "FROM users u JOIN role r ON r.id_role = u.id_role "
        "ORDER BY u.id_user"
    )


def sudah_login():
    return st.session_state.get("user") is not None


def pengguna_aktif():
    return st.session_state.get("user")


def logout():
    st.session_state["user"] = None


def form_login():
    """Tampilkan form login. Kembalikan True kalau berhasil login."""
    st.markdown("<style>[data-testid='stMainBlockContainer']{max-width:28rem}</style>", unsafe_allow_html=True)
    st.title("Masuk ke toko")
    st.caption("Catatan stok, pesanan, dan rangkaian harian.")

    with st.form("form_login"):
        username = st.text_input(
            "Username", max_chars=30,
            help="Hanya akun yang terdaftar di halaman Kelola Akun yang bisa login.",
        )
        password = st.text_input("Password", type="password", max_chars=100)
        submitted = st.form_submit_button("Masuk", type="primary")

    if submitted:
        if not username.strip() or not password:
            st.warning("Username dan password wajib diisi.")
            return False
        try:
            kolom, baris = call("sp_login", (username.strip(), password))[-1]
        except mysql.connector.Error as e:
            st.error(e.msg or "Login gagal.")
            return False
        if not baris:
            st.error("Login gagal.")
            return False
        st.session_state["user"] = dict(zip(kolom, baris[0]))
        st.rerun()

    with st.expander("Akun yang terdaftar"):
        st.dataframe(akun_terdaftar(), width="stretch", hide_index=True)
    return False
