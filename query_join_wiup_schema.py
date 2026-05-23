import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://geoportal.esdm.go.id/gis1/rest/services/Join_WIUP_vs_IPPKH/MapServer"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def get_layers():
    try:
        res = requests.get(f"{URL}?f=json", headers=HEADERS, timeout=10, verify=False)
        if res.status_code == 200:
            data = res.json()
            layers = data.get("layers", [])
            print(f"Service Title: {data.get('documentInfo', {}).get('Title')}")
            print(f"Total Layers: {len(layers)}")
            for l in layers:
                lid = l['id']
                lname = l['name']
                print(f"\n--- Layer {lid}: {lname} ---")
                
                # Fetch layer details to check schema/fields
                detail_url = f"{URL}/{lid}?f=json"
                detail_res = requests.get(detail_url, headers=HEADERS, timeout=10, verify=False)
                if detail_res.status_code == 200:
                    d_data = detail_res.json()
                    fields = d_data.get("fields", [])
                    print(f"Fields ({len(fields)}):")
                    # print first 15 fields
                    for f in fields[:20]:
                        print(f"  - {f['name']} ({f['type']})")
                    if len(fields) > 20:
                        print(f"  ... and {len(fields) - 20} more fields.")
        else:
            print(f"Failed. Status: {res.status_code}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    get_layers()
