import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://onemap.esdm.go.id/arcgis/rest/services"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def test_onemap():
    print(f"Testing: {URL}")
    try:
        res = requests.get(f"{URL}?f=json", headers=HEADERS, timeout=12, verify=False)
        print(f"Status Code: {res.status_code}")
        if res.status_code == 200:
            data = res.json()
            folders = data.get("folders", [])
            services = data.get("services", [])
            print(f"Folders found: {folders}")
            print(f"Root Services found: {len(services)}")
            for s in services[:10]:
                print(f" - {s['name']} ({s['type']})")
        else:
            print(f"Response: {res.text[:300]}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_onemap()
