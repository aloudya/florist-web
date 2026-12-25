# database.py
import streamlit as st
import mysql.connector
import pandas as pd


def get_connection():
    """Buat koneksi BARU ke MariaDB setiap kali dipanggil."""
    return mysql.connector.connect(
        host=st.secrets["mysql"]["host"],
        user=st.secrets["mysql"]["user"],
        password=st.secrets["mysql"]["password"],
        database=st.secrets["mysql"]["database"],
        port=int(st.secrets["mysql"].get("port", 3306)),
        autocommit=False,
        connection_timeout=10,
    )


def run_query(query, params=None):
    """Jalankan SELECT, kembalikan DataFrame. Koneksi dibuka-tutup per query."""
    conn = get_connection()
    try:
        return pd.read_sql(query, conn, params=params)
    finally:
        conn.close()


def run_dml(query, params=None):
    """Jalankan INSERT/UPDATE/DELETE, return rowcount."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        affected = cursor.rowcount
        cursor.close()
        return affected
    finally:
        conn.close()


def call_procedure(name, args):
    """Panggil stored procedure, kembalikan list of (columns, rows)."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.callproc(name, args)
        results = []
        for result in cursor.stored_results():
            rows = result.fetchall()
            cols = [d[0] for d in result.description] if result.description else []
            results.append((cols, rows))
        conn.commit()
        cursor.close()
        return results
    finally:
        conn.close()


# ============================================================
# ALIAS KOMPATIBILITAS UNTUK HALAMAN TIM (Iren / Hasan)
# ============================================================

CONFIG = {
    "host": st.secrets["mysql"]["host"],
    "user": st.secrets["mysql"]["user"],
    "password": st.secrets["mysql"]["password"],
    "database": st.secrets["mysql"]["database"],
    "port": int(st.secrets["mysql"].get("port", 3306)),
}


def run(query, params=None):
    """Alias dari run_query — untuk halaman yang pakai `from database import run`."""
    return run_query(query, params)


def call(name, args=()):
    """Alias dari call_procedure — untuk halaman yang pakai `from database import call`."""
    return call_procedure(name, args)


def tabel(df, **kwargs):
    """Tampilkan DataFrame dengan format standar."""
    return st.dataframe(df, use_container_width=True, hide_index=True, **kwargs)
    

def call_procedure_with_results(name, args):
    """
    Panggil SP dan kembalikan list of (columns, rows) dengan nama kolom
    dari semua result set. Setiap result set jadi dict:
      {"columns": [...], "rows": [...]}
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.callproc(name, args)
        results = []
        for result in cursor.stored_results():
            rows = result.fetchall()
            cols = [d[0] for d in result.description] if result.description else []
            results.append({"columns": cols, "rows": rows})
        conn.commit()
        cursor.close()
        return results
    finally:
        conn.close()


def render_struk(results):
    """
    Tampilkan result set SP dengan format struk rapi:
    - Result set 1 kolom + 1 baris → judul (### ...)
    - Result set multi-kolom → dataframe rapi
    """
    for res in results:
        cols, rows = res["columns"], res["rows"]
        if not rows:
            continue
        if len(cols) == 1 and len(rows) == 1:
            st.markdown(f"### {rows[0][0]}")
        else:
            df = pd.DataFrame(rows, columns=cols)
            st.dataframe(df, use_container_width=True, hide_index=True)