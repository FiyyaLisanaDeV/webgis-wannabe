import streamlit as st
import pandas as pd
import json
import os
from src.scraper import scrape_wiup_data, get_feature_count
from src.utils import parse_geojson_to_df, deduplicate_geojson
from src.presets import TARGET_PROVINCE, STRICT_WHERE_CLAUSE, WIUP_SERVICE_URL, AUTHORIZED_USERS, WHATSAPP_LINK, WMS_ENDPOINTS, VALE_KONTRAK_KARYA, SULTRA_RESERVES_DB
import folium
from streamlit_folium import st_folium
import io

def get_centroid(geom):
    if not geom or not isinstance(geom, dict):
        return None
    g_type = geom.get("type")
    coords = geom.get("coordinates", [])
    try:
        if g_type == "Point":
            return [coords[1], coords[0]]
        elif g_type == "Polygon":
            pts = coords[0]
            lats = [p[1] for p in pts if isinstance(p, list) and len(p) >= 2]
            lons = [p[0] for p in pts if isinstance(p, list) and len(p) >= 2]
            if lats and lons:
                return [sum(lats)/len(lats), sum(lons)/len(lons)]
        elif g_type == "MultiPolygon":
            all_lats = []
            all_lons = []
            for poly in coords:
                pts = poly[0]
                all_lats.extend([p[1] for p in pts if isinstance(p, list) and len(p) >= 2])
                all_lons.extend([p[0] for p in pts if isinstance(p, list) and len(p) >= 2])
            if all_lats and all_lons:
                return [sum(all_lats)/len(all_lats), sum(all_lons)/len(all_lons)]
    except Exception:
        pass
    return None

# Set Page Config
st.set_page_config(
    page_title="ESDM WIUP Scraper - SULTRA",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session States
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'active_page' not in st.session_state:
    st.session_state['active_page'] = 'dashboard'
if 'map_center' not in st.session_state:
    st.session_state['map_center'] = [-4.0, 122.0]
if 'map_zoom' not in st.session_state:
    st.session_state['map_zoom'] = 8
if 'selected_search_company' not in st.session_state:
    st.session_state['selected_search_company'] = None
if 'selected_search_reserve' not in st.session_state:
    st.session_state['selected_search_reserve'] = None

# Render Login screen if not authenticated
if not st.session_state['logged_in']:
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align: center; margin-bottom: 20px;">
            <img src="https://upload.wikimedia.org/wikipedia/commons/b/b2/Logo_of_the_Ministry_of_Energy_and_Mineral_Resources_of_the_Republic_of_Indonesia.png" width="90" style="margin-bottom: 15px;">
            <h2 style="color: #1e3c72; font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 700; margin: 0;">🔒 Portal WIUP Sultra</h2>
            <p style="color: #64748b; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 0.95rem; margin-top: 5px;">Sistem Analisis Spasial ESDM Terproteksi</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.container(border=True):
            username = st.text_input("Username", placeholder="Masukkan username admin...")
            password = st.text_input("Password", type="password", placeholder="Masukkan password...")
            login_btn = st.button("Masuk ke Dashboard 🔑", use_container_width=True, type="primary")
            
            if login_btn:
                if username in AUTHORIZED_USERS and AUTHORIZED_USERS[username] == password:
                    st.session_state['logged_in'] = True
                    st.toast("Login Berhasil! Selamat datang.", icon="🔓")
                    st.rerun()
                else:
                    st.error("Username atau Password salah! Silakan coba lagi.")
                    
        st.markdown(f"""
        <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 20px; text-align: center; margin-top: 25px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); font-family: 'Plus Jakarta Sans', sans-serif;">
            <p style="margin: 0 0 12px 0; font-size: 0.9rem; color: #475569; font-weight: 600;">⚠️ Belum Memiliki Akses Login?</p>
            <p style="margin: 0 0 15px 0; font-size: 0.85rem; color: #64748b; line-height: 1.4;">
                Pendaftaran akun dikelola secara tertutup. Hubungi administrator <b>Mulyadi Mustamin</b> untuk meminta kredensial Anda.
            </p>
            <a href="{WHATSAPP_LINK}" target="_blank" style="text-decoration: none;">
                <div style="background-color: #25D366; color: white; padding: 12px 20px; border-radius: 8px; font-weight: 600; font-size: 0.9rem; display: inline-flex; align-items: center; justify-content: center; gap: 8px; box-shadow: 0 4px 10px rgba(37, 211, 102, 0.3); transition: transform 0.2s;">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" style="vertical-align: middle;">
                        <path d="M.057 24l1.687-6.163c-1.041-1.804-1.588-3.849-1.587-5.946C.06 5.348 5.397.01 12.008.01c3.202.001 6.212 1.246 8.477 3.514 2.266 2.268 3.507 5.28 3.505 8.484-.004 6.657-5.34 11.997-11.953 11.997-2.005-.001-3.973-.502-5.724-1.455L0 24zm6.59-4.846c1.6.95 3.188 1.449 4.825 1.451 5.436 0 9.86-4.37 9.864-9.799.002-2.63-1.023-5.101-2.885-6.965C16.59 2.016 14.11 1.01 11.999 1.01 6.562 1.01 2.135 5.378 2.13 10.81c-.001 1.703.452 3.36 1.31 4.8l-.92 3.359 3.473-.919zM17.375 14.4c-.29-.145-1.72-.85-1.985-.947-.268-.099-.463-.147-.66.15-.195.295-.76.947-.93 1.14-.17.195-.34.22-.63.075-.29-.145-1.223-.45-2.33-1.439-.86-.767-1.44-1.716-1.61-2.01-.17-.294-.019-.453.125-.597.13-.13.29-.34.435-.51.145-.17.195-.29.29-.485.097-.195.048-.364-.025-.51-.073-.145-.66-1.59-.905-2.18-.24-.575-.48-.497-.66-.505-.17-.008-.365-.01-.56-.01-.195 0-.51.074-.78.364-.268.295-1.024 1.002-1.024 2.445 0 1.443 1.048 2.839 1.193 3.035.147.195 2.062 3.149 4.996 4.413.698.302 1.243.482 1.668.617.7.223 1.338.192 1.843.117.563-.083 1.72-.702 1.963-1.38.243-.678.243-1.26.17-1.38-.073-.12-.27-.195-.56-.34z"/>
                    </svg>
                    Pendaftaran via WhatsApp
                </div>
            </a>
        </div>
        """, unsafe_allow_html=True)
    st.stop()

# Custom Premium Styling Injections
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .main-header {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
    }
    
    .main-header h1 {
        font-weight: 700;
        font-size: 2.2rem;
        margin: 0;
        letter-spacing: -0.5px;
    }
    
    .main-header p {
        margin: 0.5rem 0 0 0;
        font-weight: 300;
        opacity: 0.9;
        font-size: 1.1rem;
    }
    
    .card-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 1.5rem;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
        border-left: 5px solid #2a5298;
        transition: transform 0.2s ease-in-out;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
    }
    
    .metric-title {
        font-size: 0.9rem;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }
    
    .metric-value {
        font-size: 1.8rem;
        color: #1e293b;
        font-weight: 700;
        margin: 0;
    }
    
    .badge-sultra {
        background-color: #f59e0b;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 50px;
        font-size: 0.85rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# File paths for caching/local persistence on VPS
DATA_DIR = "data"
GEOJSON_FILE = os.path.join(DATA_DIR, "wiup_sultra.geojson")
CSV_FILE = os.path.join(DATA_DIR, "wiup_sultra.csv")

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)

# Session States
if 'geojson' not in st.session_state:
    if os.path.exists(GEOJSON_FILE):
        try:
            with open(GEOJSON_FILE, 'r', encoding='utf-8') as f:
                loaded_geojson = json.load(f)
            
            # Instantly clean duplicates from the stored GeoJSON cache
            cleaned_geojson = deduplicate_geojson(loaded_geojson)
            st.session_state['geojson'] = cleaned_geojson
            
            # If duplicates were found and cleaned, rewrite the clean data to disk
            original_len = len(loaded_geojson.get("features", []))
            cleaned_len = len(cleaned_geojson.get("features", []))
            if cleaned_len < original_len:
                with open(GEOJSON_FILE, 'w', encoding='utf-8') as f:
                    json.dump(cleaned_geojson, f, ensure_ascii=False)
                # Also rewrite the clean CSV to match
                df_temp = parse_geojson_to_df(cleaned_geojson)
                df_temp.to_csv(CSV_FILE, index=False, encoding='utf-8')
        except Exception:
            st.session_state['geojson'] = None
    else:
        st.session_state['geojson'] = None

# Calculate derived dataframe
df = None
if st.session_state['geojson']:
    df = parse_geojson_to_df(st.session_state['geojson'])

# Define thematic WMS layers requested by user
thematic_wms_options = {
    "🌳 Batas Kawasan Hutan": {
        "url": "https://geoportal.esdm.go.id/gis1/services/Kawasan_Hutan/MapServer/WMSServer",
        "layers": "0",
        "attr": "KLHK / ESDM"
    },
    "⚡ Sektor Ketenagalistrikan & Jaringan Listrik": {
        "url": "https://geoportal.esdm.go.id/gis5/services/Jaringan_Listrik/MapServer/WMSServer",
        "layers": "0",
        "attr": "EBTKE / PLN"
    },
    "🔥 Panas Bumi (Geothermal)": {
        "url": "https://geoportal.esdm.go.id/gis4/services/BGD_TU/Potensi_Sumber_Daya_dan_Cadangan_Panas_Bumi/MapServer/WMSServer",
        "layers": "0",
        "attr": "Badan Geologi"
    },
    "🌊 Energi Arus Laut": {
        "url": "https://geoportal.esdm.go.id/gis5/services/BLK_A/Potensi_Energi_Arus_Laut_Indonesia/MapServer/WMSServer",
        "layers": "0",
        "attr": "EBTKE"
    },
    "☀️ Potensi Surya (PLTS)": {
        "url": "https://geoportal.esdm.go.id/gis5/services/BLK_A/Potensi_Surya_di_Lahan_Permukiman_Tanah_Terbuka_Savana/MapServer/WMSServer",
        "layers": "0",
        "attr": "EBTKE"
    },
    "💨 Kecepatan Angin (PLTB)": {
        "url": "https://geoportal.esdm.go.id/gis5/services/BLK_A/Potensi_Angin/MapServer/WMSServer",
        "layers": "0",
        "attr": "EBTKE"
    },
    "💧 Potensi Pikohidro/Mikrohidro": {
        "url": "https://geoportal.esdm.go.id/gis5/services/BLK_A/Potensi_Hidro/MapServer/WMSServer",
        "layers": "0",
        "attr": "EBTKE"
    },
    "🌋 Rawan Bencana Gempa (KRB)": {
        "url": "https://geoportal.esdm.go.id/gis2/services/Kebencanaan/KRB_Gempa_Bumi/MapServer/WMSServer",
        "layers": "0",
        "attr": "PVMBG Badan Geologi"
    },
    "🚰 Cekungan Airtanah (CAT)": {
        "url": "https://geoportal.esdm.go.id/gis4/services/BGD_AT/Cekungan_Airtanah_Indonesia/MapServer/WMSServer",
        "layers": "0",
        "attr": "PAG Badan Geologi"
    }
}

# Sidebar Panel
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/b/b2/Logo_of_the_Ministry_of_Energy_and_Mineral_Resources_of_the_Republic_of_Indonesia.png", width=80)
    
    if st.session_state.get('active_page', 'dashboard') == 'dashboard':
        st.markdown("### ⚙️ Control Center")
        st.markdown("---")
        
        st.markdown("📍 **Strict Regional Scope**")
        st.markdown(f"<span class='badge-sultra'>{TARGET_PROVINCE}</span>", unsafe_allow_html=True)
        st.markdown("Semua data dibatasi hanya untuk Provinsi Sulawesi Tenggara untuk menjaga fokus analisis pertambangan daerah (Nikel, Aspal, Emas, dll.).")
        
        st.markdown("---")
        st.markdown("🗺️ **REST API Endpoint**")
        st.text_area("ArcGIS Layer URL", WIUP_SERVICE_URL, disabled=True, height=80)
        
        st.markdown("---")
        st.markdown("🔮 **Spasial Layer Manager**")
        show_wiup = st.checkbox("⛏️ WIUP (IUP) Aktif", value=True)
        show_kk = st.checkbox("👑 KK & PKP2B (IUPK / Vale)", value=True)
        show_ippkh = st.checkbox("🌳 Overlay WIUP vs IPPKH", value=False)
        show_potensi = st.checkbox("💎 Potensi & Cadangan Minerba", value=False)
        
        st.markdown("🌐 **Peta Tematik WMS ESDM**")
        selected_thematic_layers = st.multiselect(
            "Pilih Peta Tematik (WMS):",
            options=list(thematic_wms_options.keys()),
            default=[]
        )
        
        st.markdown("---")
        
        # Run Scraper Button
        run_scrape = st.button("🚀 Ambil / Sinkronisasi Data Baru", use_container_width=True, type="primary")
        
        if run_scrape:
            with st.status("Menghubungkan ke Geoportal ESDM...", expanded=True) as status:
                try:
                    def progress_cb(pct, text):
                        status.update(label=text, state="running")
                        
                    geojson_data = scrape_wiup_data(progress_callback=progress_cb)
                    
                    # Save locally for caching
                    with open(GEOJSON_FILE, 'w', encoding='utf-8') as f:
                        json.dump(geojson_data, f, ensure_ascii=False)
                        
                    st.session_state['geojson'] = geojson_data
                    df = parse_geojson_to_df(geojson_data)
                    df.to_csv(CSV_FILE, index=False, encoding='utf-8')
                    
                    status.update(label="✓ Sinkronisasi Selesai!", state="complete", expanded=False)
                    st.toast("Data WIUP Sulawesi Tenggara Berhasil Diperbarui!", icon="✅")
                    st.rerun()
                except Exception as e:
                    status.update(label=f"✗ Gagal: {e}", state="error", expanded=True)
                    st.error(f"Gagal melakukan scraping: {e}")
        st.markdown("---")
        st.markdown("mulyadi mustamin with love wkwkw")
    else:
        st.markdown("### 🗺️ Portal Peta Premium")
        st.markdown("---")
        st.info("💡 Anda sedang membuka **Portal Peta Premium (MangoMap)**. Semua kontrol lapisan, tingkat transparansi, pencarian spasial, dan informasi satelit kini dapat diakses langsung pada panel kontrol di sebelah kiri peta.")
        st.markdown("---")
        st.markdown("mulyadi mustamin with love wkwkw")

# Custom CSS for Premium Navigation Switcher
st.markdown("""
<style>
    div[data-testid="stButton"] button {
        border-radius: 8px;
        height: 48px;
        font-weight: 700;
        font-size: 1rem;
        transition: all 0.3s ease-in-out;
    }
    /* If active (primary) */
    div[data-testid="stButton"] button[kind="primary"] {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%) !important;
        border: none !important;
        color: white !important;
        box-shadow: 0 4px 15px rgba(30, 60, 114, 0.3) !important;
    }
    /* If inactive (secondary) */
    div[data-testid="stButton"] button[kind="secondary"] {
        background: white !important;
        color: #1e3c72 !important;
        border: 1.5px solid #1e3c72 !important;
    }
    div[data-testid="stButton"] button[kind="secondary"]:hover {
        background: rgba(30, 60, 114, 0.05) !important;
        transform: translateY(-2px);
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
    }
    div[data-testid="stButton"] button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(30, 60, 114, 0.4) !important;
    }
</style>
""", unsafe_allow_html=True)

col_nav1, col_nav2 = st.columns([1, 1])
with col_nav1:
    if st.button("📊 PANEL DASHBOARD & EKSPOR DATA", use_container_width=True, type="primary" if st.session_state['active_page'] == 'dashboard' else "secondary", key="btn_nav_dashboard"):
        st.session_state['active_page'] = 'dashboard'
        st.rerun()
with col_nav2:
    if st.button("🗺️ PORTAL PETA PREMIUM (MANGO MAP)", use_container_width=True, type="primary" if st.session_state['active_page'] == 'mangomap' else "secondary", key="btn_nav_mangomap"):
        st.session_state['active_page'] = 'mangomap'
        st.rerun()

st.markdown("<hr style='margin-top: 10px; margin-bottom: 20px; border: 0; border-top: 1px solid rgba(0,0,0,0.1);'>", unsafe_allow_html=True)

if st.session_state['active_page'] == 'dashboard':
    # Main Dashboard Header
    st.markdown(f"""
    <div class='main-header'>
        <h1>🌍 Geoportal WIUP Sulawesi Tenggara</h1>
        <p>Portal visualisasi dan analisis spasial Wilayah Izin Usaha Pertambangan (WIUP) resmi Provinsi Sulawesi Tenggara</p>
    </div>
    """, unsafe_allow_html=True)

    # Metrics Section
    if df is not None and not df.empty:
        total_concessions = len(df)
        total_area = df['luas_sk'].sum()
        unique_kabs = df['nama_kab'].nunique()
        
        # Calculate detailed premium sub-metrics
        ippkh_count = 0
        ippkh_area = 0.0
        if 'no_ppkh' in df.columns:
            ippkh_df = df[df['no_ppkh'].notna() & (df['no_ppkh'].astype(str).str.strip() != "") & (df['no_ppkh'].astype(str).str.lower() != "null")]
            ippkh_count = len(ippkh_df)
            if 'luas_ppkh' in ippkh_df.columns:
                ippkh_area = pd.to_numeric(ippkh_df['luas_ppkh'], errors='coerce').sum()
                
        iupk_count = 0
        if 'jenis_izin' in df.columns:
            iupk_count = len(df[df['jenis_izin'].astype(str).str.strip().str.upper() == "IUPK"])
            
        st.markdown(f"""
        <div class='card-container'>
            <div class='metric-card'>
                <div class='metric-title'>Total Konsesi WIUP (IUP)</div>
                <div class='metric-value'>{total_concessions - iupk_count} IUP</div>
            </div>
            <div class='metric-card' style='border-left-color: #8B5CF6;'>
                <div class='metric-title'>KK & PKP2B (IUPK + Vale)</div>
                <div class='metric-value'>{iupk_count + len(VALE_KONTRAK_KARYA['features'])} Wilayah</div>
            </div>
            <div class='metric-card' style='border-left-color: #10b981;'>
                <div class='metric-title'>Tumpang Tindih IPPKH</div>
                <div class='metric-value'>{ippkh_count} IUP ({ippkh_area:,.2f} Ha)</div>
            </div>
            <div class='metric-card' style='border-left-color: #f59e0b;'>
                <div class='metric-title'>Kabupaten Tercover</div>
                <div class='metric-value'>{unique_kabs} Kab/Kota</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.warning("⚠️ Belum ada data lokal yang terunduh di VPS. Silakan klik tombol '🚀 Ambil / Sinkronisasi Data Baru' di panel sebelah kiri untuk memulai scraping data.")

    # Main Tabs
    tab_map, tab_table, tab_export = st.tabs(["🗺️ Peta Interaktif WIUP", "📊 Eksplorasi Data Tabular", "📥 Pusat Unduhan"])

    # Tab 1: Interactive Spatial Map
    with tab_map:
        if st.session_state['geojson']:
            st.markdown("### Portal Analisis Spasial Multi-Layer Sulawesi Tenggara")
            st.markdown("Gunakan panel kontrol di sebelah kiri untuk mengaktifkan/menonaktifkan layer spasial premium secara dinamis. Arahkan kursor atau klik wilayah/titik untuk melihat data tabular terintegrasi.")
            
            # Center around session state coordinates
            m = folium.Map(location=st.session_state['map_center'], zoom_start=st.session_state['map_zoom'], tiles=None)
            
            # 1. Google Earth Hybrid Basemap - Default
            folium.TileLayer(
                tiles='http://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}',
                attr='Google Earth Hybrid',
                name='🌍 Google Earth Hybrid',
                overlay=False,
                control=True
            ).add_to(m)
            
            # 2. Google Earth Satellite
            folium.TileLayer(
                tiles='http://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
                attr='Google Earth Satellite',
                name='🛰️ Google Earth Satellite',
                overlay=False,
                control=True
            ).add_to(m)
            
            # 3. Maxar High-Res (Esri World Imagery)
            folium.TileLayer(
                tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                attr='Esri, Maxar, Earthstar Geographics, and the GIS User Community',
                name='🛰️ Maxar High-Res (Esri)',
                overlay=False,
                control=True
            ).add_to(m)
            
            # 4. CartoDB Positron
            folium.TileLayer(
                tiles='cartodbpositron',
                attr='CartoDB Positron',
                name='🗺️ CartoDB Positron (Clean Light)',
                overlay=False,
                control=True
            ).add_to(m)
            
            # 5. OpenStreetMap
            folium.TileLayer(
                tiles='openstreetmap',
                attr='OpenStreetMap',
                name='🛣️ OpenStreetMap (Standard)',
                overlay=False,
                control=True
            ).add_to(m)
            
            # Render extra thematic WMS layers if selected in the sidebar
            for name in selected_thematic_layers:
                wms_info = thematic_wms_options[name]
                folium.raster_layers.WmsTileLayer(
                    url=wms_info["url"],
                    layers=wms_info["layers"],
                    fmt="image/png",
                    transparent=True,
                    name=name,
                    overlay=True,
                    control=True,
                    attr=wms_info["attr"]
                ).add_to(m)
                
            features = st.session_state['geojson'].get("features", [])
            
            # 1. WIUP (IUP) ACTIVE LAYER GROUP
            if show_wiup:
                # Filter standard IUP features (exclude IUPK)
                features_iup = [f for f in features if str(f.get("properties", {}).get("jenis_izin", "IUP")).strip().upper() == "IUP"]
                
                features_op = []
                features_eksp = []
                features_other = []
                
                for f in features_iup:
                    kegiatan = str(f.get("properties", {}).get("kegiatan", "")).strip().upper()
                    if any(x in kegiatan for x in ["OPERASI", "PRODUKSI", "OP"]):
                        features_op.append(f)
                    elif any(x in kegiatan for x in ["EKSPLORASI", "EXPLORATION"]):
                        features_eksp.append(f)
                    else:
                        features_other.append(f)
                        
                groups_iup = [
                    ("⛏️ IUP Operasi Produksi", features_op, "#d97706"),  # Premium Amber
                    ("🔍 IUP Eksplorasi", features_eksp, "#0284c7"),       # Premium Blue
                    ("📁 IUP Lainnya", features_other, "#64748b")          # Sleek Slate Grey
                ]
                
                for grp_name, grp_features, color_str in groups_iup:
                    if not grp_features:
                        continue
                        
                    fg = folium.FeatureGroup(name=grp_name, overlay=True, control=True)
                    sub_geojson = {"type": "FeatureCollection", "features": grp_features}
                    
                    def make_style_func(color):
                        return lambda feature: {
                            'fillColor': color,
                            'color': color,
                            'weight': 1.5,
                            'fillOpacity': 0.55
                        }
                        
                    folium.GeoJson(
                        sub_geojson,
                        style_function=make_style_func(color_str),
                        highlight_function=lambda feature: {
                            'weight': 3.5,
                            'fillOpacity': 0.8,
                            'color': '#ef4444'
                        },
                        tooltip=folium.GeoJsonTooltip(
                            fields=['nama_usaha', 'sk_iup', 'nama_kab', 'luas_sk', 'kegiatan', 'komoditas'],
                            aliases=['Perusahaan:', 'SK IUP:', 'Kabupaten:', 'Luas (Ha):', 'Kegiatan:', 'Komoditas:'],
                            localize=True,
                            sticky=False,
                            labels=True,
                            style="""
                                background-color: #ffffff;
                                border: 1px solid #cbd5e1;
                                border-radius: 8px;
                                box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
                                font-family: 'Plus Jakarta Sans', sans-serif;
                                font-size: 13px;
                                padding: 8px;
                                color: #1e293b;
                            """
                        )
                    ).add_to(fg)
                    fg.add_to(m)
                    
            # 2. KK & PKP2B (IUPK / PT VALE INDONESIA TBK) LAYER GROUP
            if show_kk:
                # Filter IUPK from scraped data
                features_iupk = [f for f in features if str(f.get("properties", {}).get("jenis_izin", "")).strip().upper() == "IUPK"]
                # Combine with Vale blocks preset
                kk_features = features_iupk + VALE_KONTRAK_KARYA["features"]
                
                if kk_features:
                    fg_kk = folium.FeatureGroup(name="👑 KK & PKP2B (IUPK / Vale)", overlay=True, control=True)
                    sub_geojson = {"type": "FeatureCollection", "features": kk_features}
                    
                    folium.GeoJson(
                        sub_geojson,
                        style_function=lambda feature: {
                            'fillColor': '#8B5CF6',  # Royal Purple
                            'color': '#F59E0B',      # Gold outline
                            'weight': 2.5,
                            'fillOpacity': 0.60
                        },
                        highlight_function=lambda feature: {
                            'weight': 4.0,
                            'fillOpacity': 0.80,
                            'color': '#ef4444'
                        },
                        tooltip=folium.GeoJsonTooltip(
                            fields=['nama_usaha', 'sk_iup', 'nama_kab', 'luas_sk', 'kegiatan', 'komoditas'],
                            aliases=['Perusahaan/KK:', 'No SK/IUPK:', 'Kabupaten:', 'Luas (Ha):', 'Status:', 'Komoditas:'],
                            localize=True,
                            sticky=False,
                            labels=True,
                            style="""
                                background-color: #ffffff;
                                border: 1px solid #8b5cf6;
                                border-radius: 8px;
                                box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
                                font-family: 'Plus Jakarta Sans', sans-serif;
                                font-size: 13px;
                                padding: 8px;
                                color: #1e293b;
                            """
                        )
                    ).add_to(fg_kk)
                    fg_kk.add_to(m)
                    
            # 3. OVERLAY WIUP VS IPPKH KLHK LAYER GROUP
            if show_ippkh:
                features_ippkh = [f for f in features if f.get("properties", {}).get("no_ppkh") not in [None, "", " ", "NULL", "null"]]
                
                if features_ippkh:
                    fg_ippkh = folium.FeatureGroup(name="🌳 Overlay WIUP vs IPPKH (Kawasan Hutan)", overlay=True, control=True)
                    sub_geojson = {"type": "FeatureCollection", "features": features_ippkh}
                    
                    folium.GeoJson(
                        sub_geojson,
                        style_function=lambda feature: {
                            'fillColor': '#10B981',   # Forest Green
                            'color': '#064e3b',       # Deep Green dashed border
                            'weight': 2.0,
                            'dashArray': '6, 6',
                            'fillOpacity': 0.45
                        },
                        highlight_function=lambda feature: {
                            'weight': 3.5,
                            'fillOpacity': 0.70,
                            'color': '#EF4444'
                        },
                        tooltip=folium.GeoJsonTooltip(
                            fields=['nama_usaha', 'no_ppkh', 'nama_ppkh', 'luas_ppkh', 'status', 'jenis_ppkh', 'luas_sk'],
                            aliases=['WIUP Perusahaan:', 'SK IPPKH:', 'Nama IPPKH:', 'Luas IPPKH (Ha):', 'Status IPPKH:', 'Tipe Kawasan:', 'Luas WIUP (Ha):'],
                            localize=True,
                            sticky=False,
                            labels=True,
                            style="""
                                background-color: #ffffff;
                                border: 1px solid #10b981;
                                border-radius: 8px;
                                box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
                                font-family: 'Plus Jakarta Sans', sans-serif;
                                font-size: 13px;
                                padding: 8px;
                                color: #1e293b;
                            """
                        )
                    ).add_to(fg_ippkh)
                    fg_ippkh.add_to(m)
                    
            # 4. POTENSI & SEBARAN CADANGAN POINT MARKERS
            if show_potensi:
                fg_reserves = folium.FeatureGroup(name="💎 Titik Cadangan Premium (Sultra)", overlay=True, control=True)
                
                commodity_colors = {
                    "NIKEL": "#10B981",
                    "EMAS": "#F59E0B",
                    "ASPAL": "#374151",
                    "BATUBARA": "#6B7280",
                    "BIJIH BESI": "#EF4444"
                }
                
                for idx, point in enumerate(SULTRA_RESERVES_DB):
                    color = commodity_colors.get(point["komoditas"], "#3B82F6")
                    
                    icon_html = f"""
                    <div style="position: relative; width: 28px; height: 28px;">
                        <div style="position: absolute; width: 14px; height: 14px; background-color: {color}; border-radius: 50%; top: 7px; left: 7px; box-shadow: 0 0 10px {color}; z-index: 2; border: 2px solid white;"></div>
                        <div style="position: absolute; width: 28px; height: 28px; background-color: {color}; border-radius: 50%; opacity: 0.35; animation: pulse_{idx} 1.8s infinite ease-in-out; z-index: 1;"></div>
                    </div>
                    <style>
                        @keyframes pulse_{idx} {{
                            0% {{ transform: scale(0.5); opacity: 0.8; }}
                            100% {{ transform: scale(2.2); opacity: 0; }}
                        }}
                    </style>
                    """
                    
                    popup_content = f"""
                    <div style="font-family: 'Plus Jakarta Sans', sans-serif; width: 260px; padding: 8px; color: #1e293b; line-height: 1.4;">
                        <div style="font-weight: 700; font-size: 13.5px; margin-bottom: 6px; color: #1e3c72; border-bottom: 2px solid #e2e8f0; padding-bottom: 4px;">📍 {point['nama']}</div>
                        <div style="margin-bottom: 4px; font-size: 12px;"><b>Komoditas:</b> <span style="background-color: {color}; color: white; padding: 1px 6px; border-radius: 12px; font-size: 10px; font-weight: 600;">{point['komoditas']}</span></div>
                        <div style="margin-bottom: 4px; font-size: 12px;"><b>Kabupaten:</b> {point['kabupaten']}</div>
                        <div style="margin-bottom: 4px; font-size: 12px;"><b>Estimasi Cadangan:</b> {point['estimated_reserves']}</div>
                        <div style="margin-bottom: 4px; font-size: 12px;"><b>Kadar/Kualitas:</b> {point['kadar']}</div>
                        <div style="margin-bottom: 4px; font-size: 12px;"><b>Operator:</b> {point['operator']}</div>
                        <div style="margin-top: 6px; font-size: 11px; color: #475569; background: #f8fafc; padding: 5px; border-radius: 4px; border-left: 3px solid #1e3c72;">{point['deskripsi']}</div>
                    </div>
                    """
                    
                    folium.Marker(
                        location=[point["latitude"], point["longitude"]],
                        icon=folium.DivIcon(html=icon_html, icon_size=(28, 28), icon_anchor=(14, 14)),
                        popup=folium.Popup(popup_content, max_width=290)
                    ).add_to(fg_reserves)
                    
                fg_reserves.add_to(m)
                
            # Add Search Highlights to Tab 1 Map if active
            if st.session_state['selected_search_company']:
                company_feat = None
                for f in features:
                    if f.get("properties", {}).get("nama_usaha") == st.session_state['selected_search_company']:
                        company_feat = f
                        break
                if company_feat:
                    fg_hl = folium.FeatureGroup(name="Highlight Pencarian Perusahaan", overlay=True, control=False)
                    folium.GeoJson(
                        company_feat,
                        style_function=lambda feature: {
                            'fillColor': '#ef4444',
                            'color': '#ef4444',
                            'weight': 4.5,
                            'fillOpacity': 0.80
                        },
                        tooltip=folium.GeoJsonTooltip(
                            fields=['nama_usaha', 'sk_iup', 'luas_sk', 'kegiatan', 'komoditas'],
                            aliases=['PERUSAHAAN TERKUNCI:', 'SK IUP:', 'Luas (Ha):', 'Status:', 'Komoditas:'],
                            localize=True
                        )
                    ).add_to(fg_hl)
                    fg_hl.add_to(m)
                    
            if st.session_state['selected_search_reserve']:
                res_pt = None
                for r in SULTRA_RESERVES_DB:
                    if r["nama"] == st.session_state['selected_search_reserve']:
                        res_pt = r
                        break
                if res_pt:
                    fg_res_hl = folium.FeatureGroup(name="Highlight Titik Cadangan", overlay=True, control=False)
                    folium.CircleMarker(
                        location=[res_pt["latitude"], res_pt["longitude"]],
                        radius=22,
                        color='#ef4444',
                        weight=3.5,
                        fill=True,
                        fill_color='#ef4444',
                        fill_opacity=0.35,
                        tooltip=f"TARGET CADANGAN: {res_pt['nama']}"
                    ).add_to(fg_res_hl)
                    fg_res_hl.add_to(m)
                
            # Add collapsed Layer Control
            folium.LayerControl(position='topright', collapsed=True).add_to(m)
            
            # Render map in Streamlit
            st_folium(m, width="100%", height=580, returned_objects=[])
        else:
            st.info("Silakan sinkronisasi data baru di sidebar untuk melihat visualisasi peta spasial.")

    # Tab 2: Tabular Explorer
    with tab_table:
        if df is not None and not df.empty:
            st.markdown("### Tabel Konsesi Pertambangan")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                search_query = st.text_input("🔍 Cari Nama Perusahaan (Nama Usaha)", "").upper()
            with col2:
                kabs_list = ["SEMUA"] + sorted(df['nama_kab'].dropna().unique().tolist())
                selected_kab = st.selectbox("📍 Filter Kabupaten", kabs_list)
            with col3:
                keg_list = ["SEMUA"] + sorted(df['kegiatan'].dropna().unique().tolist())
                selected_keg = st.selectbox("⚙️ Filter Kegiatan / Status", keg_list)
                
            # Filter Logic
            filtered_df = df.copy()
            if search_query:
                filtered_df = filtered_df[filtered_df['nama_usaha'].str.contains(search_query, na=False)]
            if selected_kab != "SEMUA":
                filtered_df = filtered_df[filtered_df['nama_kab'] == selected_kab]
            if selected_keg != "SEMUA":
                filtered_df = filtered_df[filtered_df['kegiatan'] == selected_keg]
                
            st.markdown(f"Menampilkan **{len(filtered_df)}** hasil penyaringan.")
            
            # Display DataFrame
            display_cols = ['objectid', 'nama_usaha', 'badan_usah', 'nama_kab', 'sk_iup', 'luas_sk', 'kegiatan', 'tgl_berlak', 'tgl_akhir']
            available_cols = [c for c in display_cols if c in filtered_df.columns]
            st.dataframe(filtered_df[available_cols], use_container_width=True, hide_index=True)
        else:
            st.info("Silakan sinkronisasi data baru di sidebar untuk menjelajahi data tabular.")

    # Tab 3: Download Center
    with tab_export:
        if st.session_state['geojson'] and df is not None and not df.empty:
            st.markdown("### 📥 Ekspor Data Hasil Scraping")
            st.markdown("Unduh seluruh data spasial WIUP Sulawesi Tenggara resmi dalam berbagai format standar yang siap diintegrasikan dengan SIG eksternal (seperti QGIS, ArcGIS, Google Earth) atau Microsoft Excel.")
            
            col_geojson, col_excel, col_csv = st.columns(3)
            
            with col_geojson:
                st.markdown("#### 📂 Format Spasial GeoJSON")
                st.markdown("Ideal untuk aplikasi GIS seperti **QGIS, ArcGIS**, atau visualisasi mapbox/leaflet. Menyimpan data koordinat spasial polygon yang akurat.")
                geojson_str = json.dumps(st.session_state['geojson'], ensure_ascii=False)
                st.download_button(
                    label="Unduh .geojson (Koordinat Spasial)",
                    data=geojson_str,
                    file_name="wiup_sultra.geojson",
                    mime="application/geo+json",
                    use_container_width=True
                )
                
            with col_excel:
                st.markdown("#### 📊 Format Excel (.xlsx)")
                st.markdown("Format tabel terstruktur lengkap yang siap dianalisis menggunakan **Microsoft Excel** atau Google Sheets.")
                
                output_excel = io.BytesIO()
                with pd.ExcelWriter(output_excel, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name="WIUP SULTRA")
                excel_data = output_excel.getvalue()
                
                st.download_button(
                    label="Unduh .xlsx (Tabel Excel)",
                    data=excel_data,
                    file_name="wiup_sultra.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
                
            with col_csv:
                st.markdown("#### 📄 Format CSV (Plain Text)")
                st.markdown("Format teks murni terpisah koma yang universal, cocok untuk pemrosesan Python, R, atau database relational.")
                csv_str = df.to_csv(index=False, encoding='utf-8')
                st.download_button(
                    label="Unduh .csv (Teks Murni)",
                    data=csv_str,
                    file_name="wiup_sultra.csv",
                    mime="text/csv",
                    use_container_width=True
                )
                
            st.markdown("---")
            st.markdown("ℹ️ **Informasi Koordinat**: Proyeksi spasial data hasil scraping menggunakan sistem **WGS 84 (EPSG:4326)** yang merupakan standar koordinat lintang & bujur global.")
        else:
            st.info("Silakan sinkronisasi data baru di sidebar untuk memunculkan panel unduhan ekspor.")

elif st.session_state['active_page'] == 'mangomap':
    if not st.session_state.get('geojson'):
        st.info("Silakan lakukan sinkronisasi data terlebih dahulu di Panel Dashboard.")
    else:
        st.markdown("""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700&display=swap');
            .bridge-card {
                background: white; 
                border-radius: 16px; 
                border: 1px solid #E6E9EF; 
                padding: 45px 30px; 
                text-align: center; 
                max-width: 650px; 
                margin: 40px auto; 
                box-shadow: 0 10px 30px rgba(0,0,0,0.03); 
                font-family: 'Plus Jakarta Sans', sans-serif;
            }
            .bridge-icon-container {
                width: 80px; 
                height: 80px; 
                background-color: #FFEBEB; 
                border-radius: 50%; 
                display: inline-flex; 
                align-items: center; 
                justify-content: center; 
                margin-bottom: 25px; 
                color: #FF4B4B;
            }
            .bridge-title {
                color: #31333F; 
                font-weight: 700; 
                margin: 0 0 12px 0; 
                font-size: 1.65rem;
            }
            .bridge-desc {
                color: #555762; 
                font-size: 0.95rem; 
                line-height: 1.6; 
                margin: 0 0 30px 0;
            }
            .bridge-button {
                background-color: #FF4B4B; 
                color: white !important; 
                padding: 14px 32px; 
                border-radius: 8px; 
                font-weight: 700; 
                font-size: 0.98rem; 
                display: inline-flex; 
                align-items: center; 
                justify-content: center; 
                gap: 8px; 
                box-shadow: 0 4px 15px rgba(255, 75, 75, 0.25); 
                transition: transform 0.2s, opacity 0.2s;
                text-decoration: none;
                border: none;
                cursor: pointer;
            }
            .bridge-button:hover {
                opacity: 0.95;
                transform: translateY(-1px);
            }
        </style>
        """, unsafe_allow_html=True)
        
        # We render a small, clean HTML frame containing the dynamic redirect logic
        html_code = """
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700&family=Material+Symbols+Outlined&display=swap" rel="stylesheet"/>
        <div class="bridge-card" style="background: white; border-radius: 16px; border: 1px solid #E6E9EF; padding: 45px 30px; text-align: center; max-width: 600px; margin: 10px auto; box-shadow: 0 8px 24px rgba(0,0,0,0.03); font-family: 'Plus Jakarta Sans', sans-serif;">
            <div class="bridge-icon-container" style="width: 72px; height: 72px; background-color: #FFEBEB; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; margin-bottom: 20px; color: #FF4B4B;">
                <span class="material-symbols-outlined" style="font-size: 36px; font-weight: bold;">map</span>
            </div>
            <h2 class="bridge-title" style="color: #31333F; font-weight: 700; margin: 0 0 10px 0; font-size: 1.5rem;">🗺️ Portal Spasial WebGIS Premium</h2>
            <p class="bridge-desc" style="color: #555762; font-size: 0.92rem; line-height: 1.5; margin: 0 0 25px 0;">
                Peta Spasial Premium <b>MangoMap Sultra</b> kini telah dialokasikan ke portal mandiri berkecepatan tinggi pada <b>Port 8502</b> untuk memaksimalkan ruang interaksi peta dan kinerja GIS.
            </p>
            <a id="webgis-link" href="#" target="_blank" style="text-decoration: none;">
                <button class="bridge-button" style="background-color: #FF4B4B; color: white; padding: 13px 26px; border-radius: 8px; font-weight: 700; font-size: 0.95rem; display: inline-flex; align-items: center; justify-content: center; gap: 8px; box-shadow: 0 4px 12px rgba(255, 75, 75, 0.25); border: none; cursor: pointer; transition: transform 0.2s;">
                    <span>Buka Portal Peta Premium (Port 8502) 🚀</span>
                </button>
            </a>
        </div>
        <script>
            // Dynamically detect current browser hostname and point to port 8502
            const hostname = window.location.hostname;
            const protocol = window.location.protocol;
            const targetUrl = `${protocol}//${hostname}:8502`;
            document.getElementById('webgis-link').href = targetUrl;
        </script>
        """
        import streamlit.components.v1 as components
        components.html(html_code, height=380, scrolling=False)

