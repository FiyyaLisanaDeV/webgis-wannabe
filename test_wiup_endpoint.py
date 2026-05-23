import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

TEST_URLS = [
    "https://momi.minerba.esdm.go.id/gisserver/rest/services/Pusat/WIUP_Publish/MapServer",
    "https://momi.minerba.esdm.go.id/gisserver/rest/services/Pusat/WIUP_Publish/FeatureServer",
    "https://momi.minerba.esdm.go.id/gisserver/rest/services/Pusat/WIUP_Terminasi/MapServer",
    "https://momi.minerba.esdm.go.id/gisserver/rest/services/Pusat/WIUP_Terminasi/FeatureServer"
]

def test_paths():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    for url in TEST_URLS:
        print(f"\nTesting: {url}")
        try:
            res = requests.get(f"{url}?f=json", headers=headers, timeout=10, verify=False)
            print(f"Status Code: {res.status_code}")
            if res.status_code == 200:
                data = res.json()
                if "error" in data:
                    print(f"Server Error JSON: {data['error']}")
                else:
                    print(f"Success! Name: {data.get('documentInfo', {}).get('Title') or 'No Title'}")
                    layers = data.get("layers", [])
                    print(f"Found {len(layers)} Layers:")
                    for l in layers:
                        print(f"  - Layer ID {l['id']}: {l['name']}")
            else:
                print(f"HTML Body preview: {res.text[:200]}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    test_paths()
