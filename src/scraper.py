import requests
import json
import urllib3
import time
from .presets import WIUP_SERVICE_URL, STRICT_WHERE_CLAUSE, TARGET_PROVINCE
from .utils import deduplicate_geojson

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_layer_metadata(layer_url=WIUP_SERVICE_URL):
    """
    Fetches the metadata of the ArcGIS layer to check capacities.
    """
    url = f"{layer_url}?f=json"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10, verify=False)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error fetching layer metadata: {e}")
    return {}

def get_feature_count(layer_url=WIUP_SERVICE_URL, where_clause=STRICT_WHERE_CLAUSE):
    """
    Gets the total number of features matching the criteria.
    """
    url = f"{layer_url}/query"
    params = {
        "where": where_clause,
        "returnCountOnly": "true",
        "f": "json"
    }
    try:
        response = requests.get(url, params=params, headers=HEADERS, timeout=10, verify=False)
        if response.status_code == 200:
            data = response.json()
            return data.get("count", 0)
    except Exception as e:
        print(f"Error getting feature count: {e}")
    return 0

def scrape_wiup_data(layer_url=WIUP_SERVICE_URL, where_clause=STRICT_WHERE_CLAUSE, progress_callback=None):
    """
    Scrapes the spatial features from the ArcGIS MapServer layer.
    Features are returned as a unified GeoJSON FeatureCollection.
    Handles pagination dynamically.
    """
    metadata = get_layer_metadata(layer_url)
    max_record_count = metadata.get("maxRecordCount", 1000)
    advanced_query = metadata.get("advancedQueryCapabilities", {})
    supports_pagination = advanced_query.get("supportsPagination", True)
    
    total_count = get_feature_count(layer_url, where_clause)
    print(f"Total features to fetch: {total_count} (Server Max Record Limit: {max_record_count})")
    
    if total_count == 0:
        return {"type": "FeatureCollection", "features": []}
        
    all_features = []
    
    # Setup query endpoint
    query_url = f"{layer_url}/query"
    
    # If the total dataset fits in a single request, pull it in one shot!
    if total_count <= max_record_count:
        params = {
            "where": where_clause,
            "outSR": "4326",
            "returnGeometry": "true",
            "outFields": "*",
            "f": "geojson"
        }
        if progress_callback:
            progress_callback(0.3, "Sending request to ESDM Geoportal...")
            
        try:
            res = requests.get(query_url, params=params, headers=HEADERS, timeout=30, verify=False)
            if res.status_code == 200:
                geojson_data = res.json()
                all_features = geojson_data.get("features", [])
                if progress_callback:
                    progress_callback(1.0, f"✓ Successfully fetched {len(all_features)} WIUP features!")
            else:
                raise Exception(f"HTTP Error: {res.status_code}")
        except Exception as e:
            print(f"Error fetching direct dataset: {e}")
            if progress_callback:
                progress_callback(1.0, f"✗ Error: {e}")
            raise e
            
    else:
        # If total count is larger than max_record_count, paginate
        offset = 0
        batch_size = max_record_count
        
        while offset < total_count:
            percent = min(offset / total_count, 0.99)
            msg = f"Fetching batch {offset // batch_size + 1}... ({offset}/{total_count} records)"
            if progress_callback:
                progress_callback(percent, msg)
                
            print(msg)
            
            params = {
                "where": where_clause,
                "outSR": "4326",
                "returnGeometry": "true",
                "outFields": "*",
                "resultOffset": offset,
                "resultRecordCount": batch_size,
                "f": "geojson"
            }
            
            # Simple retry mechanism
            for retry in range(3):
                try:
                    res = requests.get(query_url, params=params, headers=HEADERS, timeout=20, verify=False)
                    if res.status_code == 200:
                        batch_data = res.json()
                        features = batch_data.get("features", [])
                        if not features:
                            break # No more features
                        all_features.extend(features)
                        break
                    else:
                        raise Exception(f"HTTP status: {res.status_code}")
                except Exception as e:
                    print(f"Retry {retry + 1} failed for offset {offset}: {e}")
                    time.sleep(2)
            else:
                # Failed all retries
                if progress_callback:
                    progress_callback(1.0, f"✗ Error: Failed to fetch records at offset {offset}")
                raise Exception(f"Failed to fetch records at offset {offset} after multiple retries")
                
            offset += batch_size
            
        if progress_callback:
            progress_callback(1.0, f"✓ Successfully paginated and fetched {len(all_features)} features!")
            
    # Package into a standard FeatureCollection
    output_geojson = {
        "type": "FeatureCollection",
        "crs": {
            "type": "name",
            "properties": {
                "name": "urn:ogc:def:crs:OGC:1.3:CRS84"
            }
        },
        "features": all_features
    }
    
    # Deduplicate features to remove twins/clones
    output_geojson = deduplicate_geojson(output_geojson)
    
    return output_geojson
