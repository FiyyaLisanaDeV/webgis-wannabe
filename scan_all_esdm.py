import requests
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

ENDPOINTS = [
    "https://geoportal.esdm.go.id/gis2/rest/services",
    "https://geoportal.esdm.go.id/gis3/rest/services",
    "https://geoportal.esdm.go.id/gis4/rest/services",
    "https://geoportal.esdm.go.id/gis5/rest/services",
    "https://geoportal.esdm.go.id/monaresia/rest/services"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def scan_path(base_url, folder=""):
    url = f"{base_url}/{folder}?f=json" if folder else f"{base_url}?f=json"
    try:
        response = requests.get(url, headers=HEADERS, timeout=8, verify=False)
        if response.status_code == 200:
            data = response.json()
            services = data.get("services", [])
            
            for s in services:
                name = s['name']
                stype = s['type']
                full_name = f"{folder}/{name}" if folder else name
                
                # Check for keywords
                name_lower = name.lower()
                if any(kw in name_lower for kw in ["wiup", "iup", "minerba", "tambang", "coal", "batubara", "mineral", "konsesi", "izin"]):
                    print(f"\n[FOUND MATCH] Server: {base_url}")
                    print(f" - Path: {full_name} ({stype})")
                    print(f" - URL: {base_url}/{name}/{stype}")
            
            # If root, recursively scan folders
            if not folder:
                folders = data.get("folders", [])
                for f in folders:
                    scan_path(base_url, f)
        else:
            # Silence 404s/500s unless root
            if not folder:
                print(f"Failed to scan root of {base_url}. Status: {response.status_code}")
    except Exception as e:
        if not folder:
            print(f"Error scanning root of {base_url}: {e}")

def main():
    print("Starting recursive scan of all public ESDM ArcGIS REST endpoints...")
    for base in ENDPOINTS:
        print(f"\nScanning: {base}")
        scan_path(base)
    print("\nScan completed!")

if __name__ == "__main__":
    main()
