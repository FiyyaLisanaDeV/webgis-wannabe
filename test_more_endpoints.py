import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

TEST_URLS = [
    "https://geoportal.esdm.go.id/gis1/rest/services",
    "https://geoportal.esdm.go.id/minerba/arcgis/rest/services",
    "https://geoportal.esdm.go.id/minerba/rest/services",
    "https://minerba.esdm.go.id/arcgis/rest/services"
]

def test():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    for url in TEST_URLS:
        print(f"Testing: {url}")
        try:
            res = requests.get(f"{url}?f=json", headers=headers, timeout=5, verify=False)
            print(f" -> Status: {res.status_code}")
            if res.status_code == 200:
                print(f" -> Reachable! Services: {res.json().get('services', [])[:5]}")
        except Exception as e:
            print(f" -> Error: {e}")

if __name__ == "__main__":
    test()
