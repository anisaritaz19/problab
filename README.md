# ProbLab

    problab/
    ├── app.py            (tampilan)
    ├── backend.py        (hitungan dan Gemini)
    └── requirements.txt

## Fungsi backend untuk app.py
- PARAMETER, DISKRIT : daftar distribusi dan nilai awal
- langkah(nama, q, x) : (rumus, daftar langkah) -> st.latex
- ringkasan(nama, q, x) : peluang, kumulatif, mean, variansi
- data_grafik(nama, q) : x, y
- simulasi(nama, q, jumlah) : data acak
- tanya_gemini(api_key, nama, q, x) : teks

## Menjalankan lokal
1. pip install -r requirements.txt
2. Buat .streamlit/secrets.toml berisi: GEMINI_API_KEY = "kunci-kamu"
3. streamlit run app.py

## Deploy ke Streamlit Community Cloud
1. Buat API key di Google AI Studio.
2. Upload app.py, backend.py, requirements.txt ke GitHub (JANGAN upload secrets.toml).
3. Buka share.streamlit.io, login GitHub, Create app, pilih repo dan app.py.
4. Di Advanced settings > Secrets, isi: GEMINI_API_KEY = "kunci-kamu"
5. Klik Deploy.
