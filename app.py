import time
import numpy as np
import plotly.express as px
import streamlit as st
import backend as b

st.set_page_config(page_title="ProbLab", page_icon="")
st.title("ProbLab")

# 1. Input
nama = st.sidebar.selectbox("Distribusi", list(b.PARAMETER))
q = {}
for k, v in b.PARAMETER[nama].items():
    q[k] = st.sidebar.number_input(k, value=v, key=nama + k)

if nama in b.DISKRIT:
    x = st.sidebar.number_input("k", value=3, step=1, key=nama + "x")
else:
    awal = 0.5 if nama == "Beta" else 3.0
    x = st.sidebar.number_input("x", value=awal, key=nama + "x")

# 2. Hitung
try:
    hasil = b.ringkasan(nama, q, x)
    rumus, langkah = b.langkah(nama, q, x)
except (ValueError, OverflowError) as e:
    st.error(f"Input tidak valid: {e}")
    st.stop()

kolom = st.columns(4)
for c, (label, nilai) in zip(kolom, hasil.items()):
    c.metric(label.title(), f"{nilai:.4f}")

tab1, tab2, tab3, tab4 = st.tabs(["Langkah", "Grafik", "Simulasi", "Gemini AI"])

# 3. Rumus dan step by step
with tab1:
    st.latex(rumus)
    for i, baris in enumerate(langkah, 1):
        st.write(f"**Langkah {i}**")
        st.latex(baris)

# 4. Grafik interaktif
with tab2:
    gx, gy = b.data_grafik(nama, q)
    gambar = px.bar if nama in b.DISKRIT else px.line
    fig = gambar(x=gx, y=gy, labels={"x": "x", "y": "peluang"})
    fig.add_vline(x=x, line_dash="dash")
    st.plotly_chart(fig)

# 5. Simulasi berjalan
with tab3:
    jumlah = st.slider("Jumlah sampel", 100, 5000, 1000, step=100)
    if st.button("Mulai simulasi"):
        data = b.simulasi(nama, q, jumlah)
        tempat = st.empty()
        for n in np.linspace(20, jumlah, 25).astype(int):
            fig = px.histogram(x=data[:n], title=f"{n} sampel, rata-rata {data[:n].mean():.3f}")
            tempat.plotly_chart(fig, key=f"sim{n}")
            time.sleep(0.1)

# 6. Gemini
with tab4:
    if st.button("Buat interpretasi dan studi kasus"):
        try:
            with st.spinner("Gemini sedang menulis..."):
                st.markdown(b.tanya_gemini(st.secrets["GEMINI_API_KEY"], nama, q, x))
        except Exception as e:
            st.error(f"Gagal memanggil Gemini: {e}")
