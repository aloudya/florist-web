import streamlit as st
import pandas as pd
from database import run_query

st.set_page_config(page_title="Laporan", page_icon="📈", layout="wide")
st.title("📈 Laporan & Analitik")
st.caption("Fitur 21, 22, 23 — Laporan pendapatan harian, per jenis, dan bulanan")

# =================== FITUR 21 ===================
st.header("📅 Laporan Pendapatan Harian (Fitur 21)")

df_harian = run_query("SELECT * FROM v_laporan_pendapatan_harian")
if df_harian.empty:
    st.info("Belum ada data pendapatan.")
else:
    st.dataframe(df_harian, use_container_width=True, hide_index=True)

    st.caption("📊 Grafik Pendapatan Harian")
    chart_data = df_harian[["Tanggal", "Total_Pendapatan"]].copy()
    chart_data["Tanggal"] = pd.to_datetime(chart_data["Tanggal"])
    st.bar_chart(chart_data.set_index("Tanggal"))

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Hari", len(df_harian))
    c2.metric("Total Transaksi", int(df_harian["Jumlah_Pesanan"].sum()))
    c3.metric("Total Pendapatan", f"Rp {int(df_harian['Total_Pendapatan'].sum()):,}")

st.divider()

# =================== FITUR 22 ===================
st.header("📊 Laporan Pendapatan per Jenis Pesanan (Fitur 22)")

df_jenis = run_query("SELECT * FROM v_laporan_pendapatan_jenis")
if df_jenis.empty:
    st.info("Belum ada data.")
else:
    st.dataframe(df_jenis, use_container_width=True, hide_index=True)

    chart = df_jenis[["Jenis_Pesanan", "Total_Pendapatan"]].copy()
    st.bar_chart(chart.set_index("Jenis_Pesanan"))

    st.caption("Perbandingan:")
    total = df_jenis["Total_Pendapatan"].sum()
    for _, row in df_jenis.iterrows():
        pct = row["Total_Pendapatan"] / total * 100
        st.markdown(f"- **{row['Jenis_Pesanan'].title()}**: Rp {int(row['Total_Pendapatan']):,} ({pct:.1f}%)")

st.divider()

# =================== FITUR 23 ===================
st.header("📅 Laporan Bulanan (Fitur 23)")

df_bulanan = run_query("SELECT * FROM v_laporan_bulanan")
if df_bulanan.empty:
    st.info("Belum ada data.")
else:
    df_bulanan["Periode"] = df_bulanan["Tahun"].astype(str) + "-" + df_bulanan["Bulan"].astype(str).str.zfill(2)
    st.dataframe(
        df_bulanan[["Periode", "Tahun", "Bulan", "Total_Order", "Total_Revenue"]],
        use_container_width=True,
        hide_index=True
    )

    st.caption("📊 Grafik Pendapatan Bulanan")
    chart = df_bulanan[["Periode", "Total_Revenue"]].copy()
    st.bar_chart(chart.set_index("Periode"))