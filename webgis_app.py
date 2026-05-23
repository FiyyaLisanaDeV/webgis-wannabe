import streamlit as st
import json
import os
from src.presets import AUTHORIZED_USERS, VALE_KONTRAK_KARYA, SULTRA_RESERVES_DB, WHATSAPP_LINK

# Set Page Config
st.set_page_config(
    page_title="ESDM WebGIS - SULTRA",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize Session States
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# Hiding Streamlit's default elements for a premium fullscreen canvas feel
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header, [data-testid="stHeader"], .stAppHeader {display: none !important;}
    .stAppDeployButton {display: none !important;}
    
    /* Force true 100vh fullscreen canvas for Streamlit containers */
    .stApp, .stAppViewContainer, .main, div.block-container, [data-testid="stAppViewContainer"], [data-testid="stApp"], [data-testid="stMain"], [data-testid="stVerticalBlock"], [data-testid="stVerticalBlock"] > div, div.element-container, div[data-testid="stHtml"], .stElementContainer, .stHtml {
        height: 100vh !important;
        min-height: 100vh !important;
        max-height: 100vh !important;
        overflow: hidden !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    iframe {
        border: none !important;
        width: 100% !important;
        height: 100vh !important;
        min-height: 100vh !important;
        max-height: 100vh !important;
        overflow: hidden !important;
    }
</style>
""", unsafe_allow_html=True)

# Render Login screen if not authenticated
if not st.session_state['logged_in']:
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700&display=swap');
        
        .login-title {
            color: #FF4B4B !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-weight: 700 !important;
            margin: 0 !important;
            text-align: center;
        }
        
        div[data-testid="stButton"] button {
            background-color: #FF4B4B !important;
            color: white !important;
            border: none !important;
            font-weight: 700 !important;
            transition: transform 0.2s, opacity 0.2s !important;
            border-radius: 8px !important;
            height: 46px !important;
            box-shadow: 0 4px 15px rgba(255, 75, 75, 0.2) !important;
        }
        div[data-testid="stButton"] button:hover {
            opacity: 0.9 !important;
            transform: translateY(-1px) !important;
        }
        .register-box {
            background-color: #F8F9FA;
            border: 1px solid #E6E9EF;
            border-radius: 12px;
            padding: 20px;
            text-align: center;
            margin-top: 25px;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.02);
            font-family: 'Plus Jakarta Sans', sans-serif;
        }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.3, 1])
    with col2:
        st.markdown("<br><br><br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align: center; margin-bottom: 25px;">
            <img src="https://upload.wikimedia.org/wikipedia/commons/b/b2/Logo_of_the_Ministry_of_Energy_and_Mineral_Resources_of_the_Republic_of_Indonesia.png" width="90" style="margin-bottom: 15px;">
            <h2 class="login-title">🔒 Premium WebGIS Portal</h2>
            <p style="color: #64748b; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 0.95rem; margin-top: 5px;">Sistem GIS Spasial Minerba Sulawesi Tenggara</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.container(border=True):
            st.markdown("<h4 style='text-align: center; margin-bottom: 15px; font-weight: 600; color: #31333F;'>Autentikasi Pengguna</h4>", unsafe_allow_html=True)
            username = st.text_input("Username / ID Pengguna", placeholder="Masukkan ID pengguna...")
            password = st.text_input("Kata Sandi", type="password", placeholder="Masukkan kata sandi...")
            login_btn = st.button("Masuk ke Peta Spasial 🔑", use_container_width=True)
            
            if login_btn:
                if username in AUTHORIZED_USERS and AUTHORIZED_USERS[username] == password:
                    st.session_state['logged_in'] = True
                    st.toast("Akses Diterima! Memuat WebGIS...", icon="🗺️")
                    st.rerun()
                else:
                    st.error("Username atau Password tidak cocok! Silakan coba lagi.")
                    
        st.markdown(f"""
        <div class="register-box">
            <p style="margin: 0 0 12px 0; font-size: 0.9rem; color: #31333F; font-weight: 600;">⚠️ Belum Memiliki Akses WebGIS?</p>
            <p style="margin: 0 0 15px 0; font-size: 0.85rem; color: #555762; line-height: 1.4;">
                Pendaftaran akun dikelola secara tertutup untuk pihak internal. Hubungi administrator <b>Mulyadi Mustamin</b> untuk meminta kredensial Anda.
            </p>
            <a href="{WHATSAPP_LINK}" target="_blank" style="text-decoration: none;">
                <div style="background-color: #25D366; color: white; padding: 11px 20px; border-radius: 8px; font-weight: 600; font-size: 0.88rem; display: inline-flex; align-items: center; justify-content: center; gap: 8px; box-shadow: 0 4px 10px rgba(37, 211, 102, 0.2); transition: transform 0.2s;">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" style="vertical-align: middle;">
                        <path d="M.057 24l1.687-6.163c-1.041-1.804-1.588-3.849-1.587-5.946C.06 5.348 5.397.01 12.008.01c3.202.001 6.212 1.246 8.477 3.514 2.266 2.268 3.507 5.28 3.505 8.484-.004 6.657-5.34 11.997-11.953 11.997-2.005-.001-3.973-.502-5.724-1.455L0 24zm6.59-4.846c1.6.95 3.188 1.449 4.825 1.451 5.436 0 9.86-4.37 9.864-9.799.002-2.63-1.023-5.101-2.885-6.965C16.59 2.016 14.11 1.01 11.999 1.01 6.562 1.01 2.135 5.378 2.13 10.81c-.001 1.703.452 3.36 1.31 4.8l-.92 3.359 3.473-.919zM17.375 14.4c-.29-.145-1.72-.85-1.985-.947-.268-.099-.463-.147-.66.15-.195.295-.76.947-.93 1.14-.17.195-.34.22-.63.075-.29-.145-1.223-.45-2.33-1.439-.86-.767-1.44-1.716-1.61-2.01-.17-.294-.019-.453.125-.597.13-.13.29-.34.435-.51.145-.17.195-.29.29-.485.097-.195.048-.364-.025-.51-.073-.145-.66-1.59-.905-2.18-.24-.575-.48-.497-.66-.505-.17-.008-.365-.01-.56-.01-.195 0-.51.074-.78.364-.268.295-1.024 1.002-1.024 2.445 0 1.443 1.048 2.839 1.193 3.035.147.195 2.062 3.149 4.996 4.413.698.302 1.243.482 1.668.617.7.223 1.338.192 1.843.117.563-.083 1.72-.702 1.963-1.38.243-.678.243-1.26.17-1.38-.073-.12-.27-.195-.56-.34z"/>
                    </svg>
                    Hubungi via WhatsApp
                </div>
            </a>
        </div>
        """, unsafe_allow_html=True)
    st.stop()

# Serve premium map interface once authenticated
GEOJSON_FILE = "data/wiup_sultra.geojson"

# Fallback empty feature collection if file doesn't exist yet
geojson_data = {"type": "FeatureCollection", "features": []}
if os.path.exists(GEOJSON_FILE):
    try:
        with open(GEOJSON_FILE, "r", encoding="utf-8") as f:
            geojson_data = json.load(f)
    except Exception:
        pass

# Load template and inject datasets
try:
    with open("src/mangomap_template.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    
    wiup_json = json.dumps(geojson_data)
    vale_json = json.dumps(VALE_KONTRAK_KARYA)
    reserves_json = json.dumps(SULTRA_RESERVES_DB)
    
    html_content = html_content.replace("{{WIUP_GEOJSON}}", wiup_json)
    html_content = html_content.replace("{{VALE_GEOJSON}}", vale_json)
    html_content = html_content.replace("{{RESERVES_DB}}", reserves_json)
    
    # Render premium responsive map at full screen height
    import streamlit.components.v1 as components
    components.html(html_content, height=1000, scrolling=False)
except Exception as e:
    st.error(f"Gagal memuat Portal Peta Spasial Premium: {str(e)}")
