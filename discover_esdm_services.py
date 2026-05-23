import requests
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ENDPOINTS = [
    "https://momi.minerba.esdm.go.id/gisserver/rest/services/",
    "https://geoportal.esdm.go.id/gis2/rest/services/",
    "https://geoportal.esdm.go.id/gis3/rest/services/",
    "https://geoportal.esdm.go.id/gis4/rest/services/",
    "https://geoportal.esdm.go.id/gis5/rest/services/",
    "https://geoportal.esdm.go.id/monaresia/rest/services/",
    "https://datamigas.esdm.go.id/arcgis/rest/services/"
]

def discover():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    for url in ENDPOINTS:
        print(f"\n========================================\nTesting endpoint: {url}")
        try:
            # Query services list using JSON format
            query_url = f"{url.rstrip('/')}?f=json"
            response = requests.get(query_url, headers=headers, timeout=10, verify=False)
            
            if response.status_code == 200:
                print(f"[OK] Reachable! Status code: 200")
                data = response.json()
                folders = data.get("folders", [])
                services = data.get("services", [])
                
                if folders:
                    print(f"Folders: {', '.join(folders)}")
                if services:
                    print(f"Root Services ({len(services)}):")
                    for s in services[:15]:  # show up to 15
                        print(f" - {s['name']} ({s['type']})")
                    if len(services) > 15:
                        print(f" ... and {len(services) - 15} more services.")
            else:
                print(f"[FAIL] HTTP Status: {response.status_code}")
        except Exception as e:
            print(f"[FAIL] Error: {e}")

if __name__ == "__main__":
    discover()
