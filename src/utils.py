import pandas as pd
import json
from datetime import datetime

def clean_esri_timestamp(ts):
    """
    Converts Esri timestamp (milliseconds since epoch) to a readable string (YYYY-MM-DD).
    """
    if not ts or pd.isna(ts):
        return ""
    try:
        # Esri dates are typically given in milliseconds
        if isinstance(ts, (int, float)):
            return datetime.fromtimestamp(ts / 1000.0).strftime('%Y-%m-%d')
    except Exception:
        pass
    return str(ts)

def parse_geojson_to_df(geojson_data):
    """
    Converts a GeoJSON FeatureCollection into a clean Pandas DataFrame.
    """
    features = geojson_data.get("features", [])
    if not features:
        return pd.DataFrame()
        
    records = []
    for f in features:
        props = f.get("properties", {})
        # Extract object ID and key attributes
        record = {k: v for k, v in props.items()}
        records.append(record)
        
    df = pd.DataFrame(records)
    
    # Clean standard date columns if present
    date_cols = ['tgl_berlak', 'tgl_akhir', 'tgl_sk', 'created_date', 'last_edited_date']
    for col in date_cols:
        if col in df.columns:
            df[col] = df[col].apply(clean_esri_timestamp)
            
    # Clean up string columns - strip spaces and convert to uppercase for consistency
    str_cols = ['nama_usaha', 'badan_usah', 'nama_prov', 'nama_kab', 'kegiatan', 'jenis_izin', 'pejabat', 'komoditas']
    for col in str_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.upper()
            
    # Ensure numerical area column is properly parsed
    if 'luas_sk' in df.columns:
        df['luas_sk'] = pd.to_numeric(df['luas_sk'], errors='coerce').round(2)
        
    return df

def deduplicate_geojson(geojson_data):
    """
    Deduplicates features in a GeoJSON FeatureCollection.
    Features are considered duplicate if they have the same company name (nama_usaha),
    IUP permit number (sk_iup), regency (nama_kab), area (luas_sk), and geometry coordinates.
    Excludes objectid to catch duplicate entries with different internal IDs.
    """
    if not geojson_data or "features" not in geojson_data:
        return geojson_data
        
    features = geojson_data.get("features", [])
    seen = set()
    unique_features = []
    
    for f in features:
        props = f.get("properties", {})
        geom = f.get("geometry", {})
        
        # Clean fields for robust matching
        nama_usaha = str(props.get("nama_usaha", "")).strip().upper()
        sk_iup = str(props.get("sk_iup", "")).strip().upper()
        nama_kab = str(props.get("nama_kab", "")).strip().upper()
        luas_sk = str(props.get("luas_sk", "")).strip()
        
        # Serialize geometry for exact coordinate comparison
        geom_str = json.dumps(geom, sort_keys=True)
        
        # Combined key representing the entire feature's core identity (excluding objectid)
        key = (nama_usaha, sk_iup, nama_kab, luas_sk, geom_str)
        
        if key not in seen:
            seen.add(key)
            unique_features.append(f)
            
    print(f"[DEDUPLICATE] Features cleaned: {len(features)} -> {len(unique_features)}")
    
    # Return a new FeatureCollection with unique features
    return {
        "type": "FeatureCollection",
        "crs": geojson_data.get("crs", {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
        }),
        "features": unique_features
    }
