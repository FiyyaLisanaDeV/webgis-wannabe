import requests
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://momi.minerba.esdm.go.id/gisserver/rest/services"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def scan_folder(folder=""):
    url = f"{BASE_URL}/{folder}?f=json" if folder else f"{BASE_URL}?f=json"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10, verify=False)
        if response.status_code == 200:
            data = response.json()
            services = data.get("services", [])
            
            print(f"\nScanning Folder: '{folder or 'Root'}'")
            for s in services:
                name = s['name']
                stype = s['type']
                print(f" - Found Service: {name} ({stype})")
                if "wiup" in name.lower() or "iup" in name.lower() or "wilayah" in name.lower() or "kk" in name.lower() or "pkp2b" in name.lower():
                    print(f"   >>> [MATCH]: {BASE_URL}/{name}/{stype}")
            
            # If root, recursively scan subfolders
            if not folder:
                folders = data.get("folders", [])
                for f in folders:
                    scan_folder(f)
        else:
            print(f"Failed to scan '{folder}'. HTTP status: {response.status_code}")
    except Exception as e:
        print(f"Error scanning '{folder}': {e}")

if __name__ == "__main__":
    scan_folder()
