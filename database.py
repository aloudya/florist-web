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
    """
    Panggil stored procedure dan kembalikan list of (columns, rows)
    dari semua result set.
    """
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