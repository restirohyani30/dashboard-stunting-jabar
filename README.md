# Dashboard Analitik Prevalensi & Jumlah Balita Stunting Jawa Barat (2014–2025)

Aplikasi web interaktif berbasis Python dan Streamlit untuk menganalisis tren multi-tahun serta sebaran spasial kasus balita stunting pada 27 Kabupaten/Kota di Provinsi Jawa Barat.

## Anggota Kelompok
1. Resti Rohyani 
2. Lesi Listian Maulina 
3. Salsa Amalia Afifi 

## Fitur Utama Dashboard
* **7 Jenis Visualisasi Interaktif:** Choropleth Map (Sebaran Spasial), Horizontal Bar Chart (Peringkat Wilayah), Multi-Series Line Chart (Tren 2014–2025), Scatter Plot (Kasus vs Prevalensi), Annotated Heatmap (Matriks Historis A–Z), Box Plot (Distribusi & Outlier), dan Diverging Bar Chart (Perubahan Tahunan YoY).
* **3 Kontrol Filter Dinamis:** Filter Tahun (2014–2025), Filter Kategori Wilayah (Semua/Kabupaten/Kota), dan Filter Kabupaten/Kota Spesifik.
* **Tema Kesehatan Adaptif:** Mendukung tampilan *Light Mode* dan *Dark Mode* serta panduan interpretasi interaktif pada setiap grafik.

## Sumber Dataset & Sitasi Resmi
1. Dinas Kesehatan Provinsi Jawa Barat. *Persentase Balita Stunting Berdasarkan Kabupaten/Kota di Jawa Barat (2014–2024)*. Open Data Jabar ( https://galura.jabarprov.go.id/dataset/persentase-balita-stunting-berdasarkan-kabupatenkota-di-jawa-barat ).
2. Dinas Kesehatan Provinsi Jawa Barat. *Jumlah Balita Stunting Berdasarkan Kabupaten/Kota di Jawa Barat (2014–2025)*. Open Data Jabar ( https://galura.jabarprov.go.id/dataset/jumlah-balita-stunting-berdasarkan-kabupatenkota-di-jawa-barathttps://galura.jabarprov.go.id/dataset/jumlah-balita-stunting-berdasarkan-kabupatenkota-di-jawa-barat ).

## Cara Menjalankan Aplikasi di Lokal
```bash
pip install -r requirements.txt
streamlit run app.py
