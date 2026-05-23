# Configuration presets for ESDM Public Geoportal Scraper

# Strict filter to Southeast Sulawesi (Sulawesi Tenggara)
TARGET_PROVINCE = "SULAWESI TENGGARA"
STRICT_WHERE_CLAUSE = "nama_prov = 'SULAWESI TENGGARA'"

# Main public MapServer service on gis1
WIUP_SERVICE_URL = "https://geoportal.esdm.go.id/gis1/rest/services/Join_WIUP_vs_IPPKH/MapServer/0"

# Metadata describing the target layer
LAYER_METADATA = {
    "name": "Join WIUP vs IPPKH",
    "description": "Peta Wilayah Izin Usaha Pertambangan (WIUP) vs Izin Pinjam Pakai Kawasan Hutan (IPPKH) Kementerian ESDM",
    "region": "SULAWESI TENGGARA",
    "url": WIUP_SERVICE_URL
}

# Security and Registration Configurations
AUTHORIZED_USERS = {
    "esdmSultraXX1!!!": "sultramajudanterbuka",
    "fiyyalisacantik": "09Juli2016"
}
WHATSAPP_PHONE = "087812326823"
WHATSAPP_LINK = "https://wa.me/6287812326823?text=Halo%20Pak%20Mulyadi,%20saya%20ingin%20meminta%20akun%20akses%20login%20untuk%20Dashboard%20ESDM%20WIUP%20Sulawesi%20Tenggara."

# WMS Layer Endpoints from Geoportal ESDM
WMS_ENDPOINTS = {
    "kawasan_hutan": "https://geoportal.esdm.go.id/gis1/services/Kawasan_Hutan/MapServer/WMSServer",
    "potensi_mineral": "https://geoportal.esdm.go.id/gis4/services/BGD_TU/Potensi_Sumber_Daya_dan_Cadangan_Mineral_Logam/MapServer/WMSServer",
    "potensi_batubara": "https://geoportal.esdm.go.id/gis4/services/BGD_TU/Potensi_Batubara/MapServer/WMSServer",
    "bitumen_padat": "https://geoportal.esdm.go.id/gis4/services/BGD_TU/Bitumen_Padat/MapServer/WMSServer"
}

# PT Vale Indonesia Tbk Kontrak Karya Nickel Blocks in Sultra (GeoJSON Polygons format: [lng, lat])
VALE_KONTRAK_KARYA = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "properties": {
                "nama_usaha": "VALE INDONESIA TBK, PT (KONTRAK KARYA)",
                "sk_iup": "90/K/30/DJG/2014",
                "nama_kab": "KAB. KOLAKA",
                "kegiatan": "OPERASI PRODUKSI (KONTRAK KARYA)",
                "komoditas": "NIKEL",
                "luas_sk": 20286.0,
                "blok_name": "BLOK POMALAA"
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [121.52, -4.10], [121.66, -4.10], [121.66, -4.24], [121.52, -4.24], [121.52, -4.10]
                ]]
            }
        },
        {
            "type": "Feature",
            "properties": {
                "nama_usaha": "VALE INDONESIA TBK, PT (KONTRAK KARYA)",
                "sk_iup": "90/K/30/DJG/2014",
                "nama_kab": "KAB. KOLAKA UTARA",
                "kegiatan": "OPERASI PRODUKSI (KONTRAK KARYA)",
                "komoditas": "NIKEL",
                "luas_sk": 14560.0,
                "blok_name": "BLOK SUASUA"
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [120.98, -3.26], [121.14, -3.26], [121.14, -3.42], [120.98, -3.42], [120.98, -3.26]
                ]]
            }
        }
    ]
}

# Sultra Premium Mineral & Coal Reserves Database
SULTRA_RESERVES_DB = [
    # Nikel Reserves
    {
        "nama": "Cadangan Nikel Laterit Blok Pomalaa",
        "kabupaten": "KAB. KOLAKA",
        "komoditas": "NIKEL",
        "longitude": 121.59,
        "latitude": -4.17,
        "estimated_reserves": "180,000,000 WMT",
        "kadar": "1.6% - 1.9% Ni",
        "operator": "PT Vale Indonesia Tbk & PT Aneka Tambang Tbk",
        "deskripsi": "Deposit nikel saprolit dan limonit laterit berkelas dunia dengan kadar tinggi (saprolit) untuk smelter HPAL & RKEF."
    },
    {
        "nama": "Potensi Nikel Blok Mandiodo",
        "kabupaten": "KAB. KONAWE UTARA",
        "komoditas": "NIKEL",
        "longitude": 122.15,
        "latitude": -3.53,
        "estimated_reserves": "95,000,000 WMT",
        "kadar": "1.5% - 1.7% Ni",
        "operator": "KSO PT Antam Tbk & IUP Swasta",
        "deskripsi": "Salah satu deposit nikel laterit terpadat dan terbesar di semenanjung tenggara dengan cadangan saprolit melimpah."
    },
    {
        "nama": "Potensi Nikel Blok Tapunopaka",
        "kabupaten": "KAB. KONAWE UTARA",
        "longitude": 122.18,
        "latitude": -3.46,
        "komoditas": "NIKEL",
        "estimated_reserves": "60,000,000 WMT",
        "kadar": "1.6% Ni",
        "operator": "PT Aneka Tambang Tbk (UPDN Sultra)",
        "deskripsi": "Kawasan tambang nikel laterit milik Antam yang menyuplai bahan baku utama industri baja tahan karat nasional."
    },
    # Emas (Gold)
    {
        "nama": "Cadangan Emas Aluvial Rarowatu",
        "kabupaten": "KAB. BOMBANA",
        "komoditas": "EMAS",
        "longitude": 121.82,
        "latitude": -4.68,
        "estimated_reserves": "25,000,000 Ton Bijih",
        "kadar": "0.8 - 2.5 g/t Au",
        "operator": "PT Panca Logam Makmur & Tambang Rakyat",
        "deskripsi": "Sistem endapan emas plaser/aluvial legendaris di Bombana yang tersimpan di dalam sedimen sungai purba dan formasi batuan metamorf."
    },
    # Aspal (Asphalt)
    {
        "nama": "Deposit Aspal Alam Buton Blok Pasarwajo",
        "kabupaten": "KAB. BUTON",
        "komoditas": "ASPAL",
        "longitude": 122.85,
        "latitude": -5.52,
        "estimated_reserves": "650,000,000 Ton",
        "kadar": "15% - 35% Bitumen Murni",
        "operator": "PT Wijaya Karya Bitumen & BUMD",
        "deskripsi": "Deposit aspal alam terbesar di dunia (Buton Asphalt/Kabungka) yang menjadi pilar swasembada aspal nasional Indonesia."
    },
    # Batubara (Coal)
    {
        "nama": "Potensi Batubara Langgikima",
        "kabupaten": "KAB. KONAWE UTARA",
        "komoditas": "BATUBARA",
        "longitude": 122.25,
        "latitude": -3.38,
        "estimated_reserves": "12,500,000 Ton",
        "kadar": "5,200 - 5,800 kcal/kg",
        "operator": "IUP Swasta Lokal",
        "deskripsi": "Singkapan formasi pembawa batubara sub-bituminus berkalori sedang untuk pembangkit listrik lokal."
    },
    # Bijih Besi (Iron Ore)
    {
        "nama": "Deposit Besi Laterit Laonti",
        "kabupaten": "KAB. KONAWE SELATAN",
        "komoditas": "BIJIH BESI",
        "longitude": 122.72,
        "latitude": -4.11,
        "estimated_reserves": "45,000,000 Ton",
        "kadar": "48% - 53% Fe",
        "operator": "PT South Konawe Iron",
        "deskripsi": "Potensi bijih besi lateritik dekat pantai, sangat menguntungkan untuk logistik transportasi laut."
    }
]


