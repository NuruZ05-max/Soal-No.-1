import streamlit as st
import folium
from streamlit_folium import st_folium
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point, Polygon

# Konfigurasi Halaman Streamlit
st.set_page_config(layout="wide", page_title="Peta Interaktif Zonasi Konservasi")

# Judul Utama dan Ringkasan Eksekutif
st.title("Peta Interaktif Zonasi Konservasi dan Aksesibilitas Wisata Edukasi Situs Purbakala")
st.markdown("""
**Ringkasan Eksekutif:**
Kawasan cagar budaya di sekitar situs candi purbakala saat ini menghadapi ancaman dari ekspansi permukiman dan aktivitas pariwisata massal. Peta interaktif ini disusun untuk memvisualisasikan delineasi zonasi konservasi (inti dan penyangga), sebaran fasilitas edukasi, serta area kerentanan getaran. Informasi ini krusial bagi pemangku kebijakan untuk mitigasi risiko kerusakan struktur bangunan dan pengelolaan aksesibilitas wisata yang berkelanjutan.
""")

# 💾 Tahap 2: Pengolahan dan Manajemen Data
# (Dalam skenario nyata, gunakan geopandas.read_file('path_ke_file.shp') atau GeoJSON)
# Di bawah ini adalah contoh data dummy / mock data untuk keperluan demonstrasi

@st.cache_data
def load_data():
    # Data Dummy Candi (Titik/Poligon)
    df_candi = pd.DataFrame({
        'Nama Candi': ['Candi Borobudur', 'Candi Prambanan', 'Candi Mendut', 'Candi Pawon', 'Candi Sambisari', 'Candi Ratu Boko', 'Candi Cetho', 'Situs Megalitik Pokok Ngawen'],
        'Abad Pembuatan': ['Abad ke-8', 'Abad ke-9', 'Abad ke-9', 'Abad ke-9', 'Abad ke-9', 'Abad ke-8', 'Abad ke-15', 'Prasejarah'],
        'Kerajaan/Dinasti Pendiri': ['Syailendra', 'Sanjaya / Mataram Kuno', 'Syailendra', 'Syailendra', 'Mataram Kuno', 'Mataram Kuno', 'Majapahit', 'Tidak Diketahui'],
        'Status Konservasi': ['Terawat', 'Terawat', 'Terawat', 'Terawat', 'Terawat', 'Terawat', 'Terawat', 'Butuh Pemugaran'],
        'Tingkat Risiko Kerusakan': ['Sedang (Pariwisata Massal)', 'Sedang (Gempa Bumi)', 'Rendah', 'Rendah', 'Rendah (Kawasan Rendahan)', 'Sedang', 'Rendah', 'Tinggi'],
        'Periodisasi': ['Buddha', 'Hindu', 'Buddha', 'Buddha', 'Hindu', 'Hindu', 'Hindu', 'Megalitikum'],
        'Latitude': [-7.6079, -7.7520, -7.6037, -7.6062, -7.7626, -7.7705, -7.5947, -7.9621],
        'Longitude': [110.2038, 110.4915, 110.2305, 110.2196, 110.4474, 110.4894, 111.1574, 110.5123]
    })
    gdf_candi = gpd.GeoDataFrame(df_candi, geometry=gpd.points_from_xy(df_candi.Longitude, df_candi.Latitude), crs="EPSG:4326")

    # Data Dummy Fasilitas Edukasi (Titik)
    df_fasilitas = pd.DataFrame({
        'Nama Fasilitas': ['Balai Konservasi Borobudur', 'Museum Prambanan', 'Museum Karmawibhangga', 'Pusat Informasi Situs Ratu Boko'],
        'Kapasitas Pengunjung': [1000, 800, 500, 300],
        'Jenis Layanan Informasi': ['Pusat Studi, Pemandu & Laboratorium', 'Audio Visual, Artefak & Brosur', 'Galeri Foto Relief, Audio Visual', 'Peta Kawasan, Buku Panduan'],
        'Latitude': [-7.6065, -7.7495, -7.6069, -7.7700],
        'Longitude': [110.2045, 110.4925, 110.2025, 110.4880]
    })
    gdf_fasilitas = gpd.GeoDataFrame(df_fasilitas, geometry=gpd.points_from_xy(df_fasilitas.Longitude, df_fasilitas.Latitude), crs="EPSG:4326")

    # Data Dummy Pos Pemantauan (Titik)
    df_pos = pd.DataFrame({
        'Nama Pos': ['Pos Jaga Gerbang Barat Borobudur', 'Pos Keamanan Lapangan Prambanan', 'Pos Penjaga Kompleks Candi Mendut', 'Pos Jaga Loket Candi Cetho'],
        'Latitude': [-7.6085, -7.7545, -7.6040, -7.5950],
        'Longitude': [110.2010, 110.4895, 110.2310, 111.1565]
    })
    gdf_pos = gpd.GeoDataFrame(df_pos, geometry=gpd.points_from_xy(df_pos.Longitude, df_pos.Latitude), crs="EPSG:4326")

    return gdf_candi, gdf_fasilitas, gdf_pos

gdf_candi, gdf_fasilitas, gdf_pos = load_data()

# ⚡ Tahap 5: Filter Dinamis (Sidebar)
st.sidebar.header("Filter Data")
pilihan_periodisasi = st.sidebar.selectbox(
    "Pilih Periodisasi Situs:",
    options=['Semua', 'Hindu', 'Buddha', 'Megalitikum']
)

# Filter Data Candi berdasarkan pilihan
if pilihan_periodisasi != 'Semua':
    gdf_candi_filtered = gdf_candi[gdf_candi['Periodisasi'] == pilihan_periodisasi]
else:
    gdf_candi_filtered = gdf_candi

# 🗺️ Tahap 4 & 5: Kartografi, Gaya Visual, & Interaktivitas
# Inisialisasi Peta Dasar (Koordinat tengah perkiraan area candi)
m = folium.Map(location=[-7.65, 110.3], zoom_start=11)

# Membuat FeatureGroups untuk Layer Control
fg_candi = folium.FeatureGroup(name="Situs Utama (Inti Candi)")
fg_penyangga = folium.FeatureGroup(name="Zonasi Penyangga (Buffer Zone)")
fg_fasilitas = folium.FeatureGroup(name="Pusat Informasi & Fasilitas Edukasi")
fg_pos = folium.FeatureGroup(name="Pos Pemantauan/Penjaga Situs")
fg_getaran_500 = folium.FeatureGroup(name="Buffer Kerentanan Getaran (500m)", show=False)
fg_getaran_1km = folium.FeatureGroup(name="Buffer Kerentanan Getaran (1KM)", show=False)

# 1. Menambahkan Layer Situs Candi (Merah)
for idx, row in gdf_candi_filtered.iterrows():
    # Pembuatan Pop-up HTML
    popup_html = f"""
    <b>Nama Candi:</b> {row['Nama Candi']}<br>
    <b>Abad Pembuatan:</b> {row['Abad Pembuatan']}<br>
    <b>Kerajaan/Dinasti:</b> {row['Kerajaan/Dinasti Pendiri']}<br>
    <b>Status Konservasi:</b> {row['Status Konservasi']}<br>
    <b>Risiko Kerusakan:</b> {row['Tingkat Risiko Kerusakan']}<br>
    <b>Periodisasi:</b> {row['Periodisasi']}
    """
    
    # Titik Candi
    folium.CircleMarker(
        location=[row.geometry.y, row.geometry.x],
        radius=8,
        color='red',
        fill=True,
        fill_color='red',
        fill_opacity=0.9,
        popup=folium.Popup(popup_html, max_width=300),
        tooltip=row['Nama Candi']
    ).add_to(fg_candi)

    # Buffer Penyangga (Simulasi Poligon Oranye/Kuning) - Radius 200m
    folium.Circle(
        location=[row.geometry.y, row.geometry.x],
        radius=200,
        color='orange',
        fill=True,
        fill_color='yellow',
        fill_opacity=0.4,
        tooltip="Zonasi Penyangga"
    ).add_to(fg_penyangga)

    # Buffer Kerentanan Getaran 500m (Transparan gradasi)
    folium.Circle(
        location=[row.geometry.y, row.geometry.x],
        radius=500,
        color='#ff9999',
        fill=True,
        fill_color='#ff9999',
        fill_opacity=0.2,
        tooltip="Buffer Kerentanan 500m"
    ).add_to(fg_getaran_500)

    # Buffer Kerentanan Getaran 1KM (Transparan gradasi)
    folium.Circle(
        location=[row.geometry.y, row.geometry.x],
        radius=1000,
        color='#ffcccc',
        fill=True,
        fill_color='#ffcccc',
        fill_opacity=0.1,
        tooltip="Buffer Kerentanan 1KM"
    ).add_to(fg_getaran_1km)


# 2. Menambahkan Layer Fasilitas (Hijau)
for idx, row in gdf_fasilitas.iterrows():
    popup_html = f"""
    <b>Nama Fasilitas:</b> {row['Nama Fasilitas']}<br>
    <b>Kapasitas:</b> {row['Kapasitas Pengunjung']} pengunjung/hari<br>
    <b>Jenis Layanan:</b> {row['Jenis Layanan Informasi']}
    """
    folium.Marker(
        location=[row.geometry.y, row.geometry.x],
        icon=folium.Icon(color='green', icon='info-sign'),
        popup=folium.Popup(popup_html, max_width=300),
        tooltip=row['Nama Fasilitas']
    ).add_to(fg_fasilitas)


# 3. Menambahkan Layer Pos Pemantauan (Biru)
for idx, row in gdf_pos.iterrows():
    popup_html = f"<b>{row['Nama Pos']}</b>"
    folium.Marker(
        location=[row.geometry.y, row.geometry.x],
        icon=folium.Icon(color='blue', icon='flag'),
        popup=folium.Popup(popup_html, max_width=200),
        tooltip=row['Nama Pos']
    ).add_to(fg_pos)

# Tambahkan semua FeatureGroup ke peta
fg_getaran_1km.add_to(m)
fg_getaran_500.add_to(m)
fg_penyangga.add_to(m)
fg_pos.add_to(m)
fg_fasilitas.add_to(m)
fg_candi.add_to(m)

# Menambahkan Layer Control (Fitur Interaktif Checkbox)
folium.LayerControl(position='topright').add_to(m)

# 🖥️ Tahap 6: Integrasi dan Rendering
st.markdown("### Peta Interaktif WebGIS")
st_folium(m, width="100%", height=600)

# Tambahan Legenda Skala (diakali dengan markdown karena folium legend butuh setup kompleks)
st.markdown("""
---
**Legenda:**
* 🔴 Titik Merah: Situs Utama / Zonasi Inti Candi
* 🟡 Area Kuning/Oranye: Zonasi Penyangga (*Buffer Zone*)
* 🟢 Marker Hijau: Pusat Informasi & Fasilitas Edukasi Wisata
* 🔵 Marker Biru: Pos Pemantauan/Penjaga Situs
""")
