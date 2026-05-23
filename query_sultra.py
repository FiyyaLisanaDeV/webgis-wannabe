import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://geoportal.esdm.go.id/gis1/rest/services/Join_WIUP_vs_IPPKH/MapServer/0/query"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def test_query():
    # We query to count the total records first
    params = {
        "where": "nama_prov = 'SULAWESI TENGGARA'",
        "returnCountOnly": "true",
        "f": "json"
    }
    try:
        res = requests.get(URL, headers=HEADERS, params=params, timeout=10, verify=False)
        if res.status_code == 200:
            data = res.json()
            count = data.get("count", 0)
            print(f"Total WIUP records in SULAWESI TENGGARA: {count}")
            
            # Let's also fetch a single record to inspect the actual values
            params_sample = {
                "where": "nama_prov = 'SULAWESI TENGGARA'",
                "outFields": "objectid,nama_prov,nama_kab,nama_usaha,sk_iup,luas_sk",
                "resultRecordCount": 1,
                "f": "json"
            }
            res_sample = requests.get(URL, headers=HEADERS, params=params_sample, timeout=10, verify=False)
            if res_sample.status_code == 200:
                sample_data = res_sample.json()
                features = sample_data.get("features", [])
                if features:
                    print("\nSample Feature Attributes:")
                    print(features[0].get("attributes"))
                else:
                    print("No sample features found.")
            else:
                print(f"Failed to fetch sample: {res_sample.status_code}")
        else:
            print(f"Failed to fetch count. Status: {res.status_code}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_query()
