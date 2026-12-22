# database.py
import streamlit as st
import mysql.connector
import pandas as pd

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