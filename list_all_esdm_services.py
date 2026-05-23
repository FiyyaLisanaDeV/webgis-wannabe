import requests
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

SERVERS = {
    "gis3": "https://geoportal.esdm.go.id/gis3/rest/services",
    "gis4": "https://geoportal.esdm.go.id/gis4/rest/services",
    "gis5": "https://geoportal.esdm.go.id/gis5/rest/services"
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def list_all(server_name, base_url, folder=""):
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
                print(f"[{server_name}] Service: {full_name} ({stype})")
            
            # If root, scan all subfolders
            if not folder:
                folders = data.get("folders", [])
                for f in folders:
                    list_all(server_name, base_url, f)
    except Exception as e:
        print(f"Error on {server_name} folder '{folder}': {e}")

def main():
    for name, base in SERVERS.items():
        print(f"\n========================================\nLISTING ALL SERVICES ON {name.upper()}:")
        list_all(name, base)

if __name__ == "__main__":
    main()
