import requests
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://geoportal.esdm.go.id/gis1/rest/services"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def scan_gis1(folder=""):
    query_url = f"{URL}/{folder}?f=json" if folder else f"{URL}?f=json"
    try:
        response = requests.get(query_url, headers=HEADERS, timeout=8, verify=False)
        if response.status_code == 200:
            data = response.json()
            services = data.get("services", [])
            
            # Print any services in this folder
            for s in services:
                name = s['name']
                stype = s['type']
                full_name = f"{folder}/{name}" if folder else name
                print(f"[GIS1] Service: {full_name} ({stype})")
                
                # Check for keywords
                name_lower = name.lower()
                if any(kw in name_lower for kw in ["wiup", "iup", "minerba", "tambang", "coal", "batubara", "mineral", "konsesi", "izin"]):
                    print(f"   >>> [MATCH]: {URL}/{name}/{stype}")
            
            # If root, recursively scan folders
            if not folder:
                folders = data.get("folders", [])
                print(f"GIS1 Folders found: {folders}")
                for f in folders:
                    scan_gis1(f)
    except Exception as e:
        print(f"Error on GIS1 folder '{folder}': {e}")

if __name__ == "__main__":
    print("Scanning GIS1...")
    scan_gis1()
