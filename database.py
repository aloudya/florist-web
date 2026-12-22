# database.py
import streamlit as st
import mysql.connector
import pandas as pd

CONFIG = dict(host="localhost", user="root", password="", database="toko_bunga")
CONFIG = dict(st.secrets["mysql"])

@st.cache_resource
def get_connection():
    """Buat koneksi ke MariaDB (di-cache agar tidak buka-tutup terus)."""
    return mysql.connector.connect(
        host=st.secrets["mysql"]["host"],
        user=st.secrets["mysql"]["user"],
        password=st.secrets["mysql"]["password"],
        database=st.secrets["mysql"]["database"],
        port=st.secrets["mysql"]["port"]
    )

def run_query(query, params=None):
    """Jalankan SELECT, kembalikan DataFrame."""
    conn = get_connection()
    return pd.read_sql(query, conn, params=params)

def run_dml(query, params=None):
    """Jalankan INSERT/UPDATE/DELETE, return rowcount."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params or ())
    conn.commit()
    affected = cursor.rowcount
    cursor.close()
    return affected

def call_procedure(name, args):
    """Panggil stored procedure (misal sp_buat_transaksi_retail)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.callproc(name, args)
    conn.commit()
    cursor.close()

def run(sql, params=()):
    """Jalankan query, kembalikan DataFrame."""
    conn = mysql.connector.connect(**CONFIG, autocommit=True)
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        if not cur.description:
            return pd.DataFrame()
        return pd.DataFrame(cur.fetchall(), columns=cur.column_names)
    finally:
        conn.close()

def call(proc, params):
    """Panggil stored procedure, kembalikan pesan suksesnya."""
    conn = mysql.connector.connect(**CONFIG, autocommit=True)
    try:
        cur = conn.cursor()
        cur.callproc(proc, params)
        pesan = "Berhasil."
        for result in cur.stored_results():
            row = result.fetchone()
            if row:
                pesan = row[list(result.column_names).index("Pesan")]
        return pesan
    finally:
        conn.close()

def tabel(df):
    if df.empty:
        st.info("Belum ada data.")
    else:
        st.dataframe(df, width="stretch", hide_index=True)