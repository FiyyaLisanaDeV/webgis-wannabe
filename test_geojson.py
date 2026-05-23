import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://geoportal.esdm.go.id/gis1/rest/services/Join_WIUP_vs_IPPKH/MapServer/0/query"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def test_geojson():
    # Try querying with f=geojson
    params = {
        "where": "nama_prov = 'SULAWESI TENGGARA'",
        "resultRecordCount": 1,
        "outSR": "4326",
        "returnGeometry": "true",
        "outFields": "objectid,nama_prov,nama_usaha",
        "f": "geojson"
    }
    try:
        res = requests.get(URL, headers=HEADERS, params=params, timeout=10, verify=False)
        print(f"Status Code: {res.status_code}")
        
        # Check if response is valid GeoJSON
        content_type = res.headers.get("Content-Type", "")
        print(f"Content-Type: {content_type}")
        
        data = res.json()
        if "type" in data and data["type"] == "FeatureCollection":
            print("[OK] Direct GeoJSON output IS supported!")
            print(f"Sample GeoJSON Feature keys: {data['features'][0].keys()}")
            print(f"Geometry type: {data['features'][0]['geometry']['type']}")
        else:
            print("[WARN] Direct GeoJSON is NOT supported (or returned error structure).")
            print(f"Response preview: {str(data)[:200]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_geojson()
