import json
import os
import hmac
import hashlib
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from src.presets import AUTHORIZED_USERS, VALE_KONTRAK_KARYA, SULTRA_RESERVES_DB

app = FastAPI(title="ESDM WebGIS SULTRA")

SECRET_KEY = b"supersecret_esdm_sultra_geoportal_key_123987_!!@@"

def sign_cookie_value(value: str) -> str:
    signature = hmac.new(SECRET_KEY, value.encode('utf-8'), hashlib.sha256).hexdigest()
    return f"{value}.{signature}"

def verify_cookie_value(signed_value: str) -> str | None:
    if not signed_value:
        return None
    try:
        value, signature = signed_value.split(".", 1)
        expected_signature = hmac.new(SECRET_KEY, value.encode('utf-8'), hashlib.sha256).hexdigest()
        if hmac.compare_digest(signature, expected_signature):
            return value
    except Exception:
        pass
    return None

def get_logged_in_user(request: Request) -> str | None:
    session_token = request.cookies.get("session_token")
    return verify_cookie_value(session_token)

@app.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    # If already logged in, redirect to map
    if get_logged_in_user(request):
        return RedirectResponse(url="/", status_code=303)
    
    # Load login page
    login_path = "src/login.html"
    if not os.path.exists(login_path):
        raise HTTPException(status_code=500, detail="Halaman login tidak ditemukan")
        
    with open(login_path, "r", encoding="utf-8") as f:
        content = f.read()
    return HTMLResponse(content=content)

@app.post("/login")
async def login_post(username: str = Form(...), password: str = Form(...)):
    # Validate against presets
    if username in AUTHORIZED_USERS and AUTHORIZED_USERS[username] == password:
        response = JSONResponse(content={"status": "ok"})
        signed_val = sign_cookie_value(username)
        # Set cookie secure, httponly, samesite
        response.set_cookie(
            key="session_token",
            value=signed_val,
            httponly=True,
            max_age=86400 * 7, # 7 days
            samesite="lax",
            secure=False # Set False for development/HTTP compatibility, True if HTTPS is enforced
        )
        return response
    else:
        raise HTTPException(status_code=400, detail="ID Pengguna atau Kata Sandi Salah!")

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key="session_token")
    return response

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    user = get_logged_in_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=303)
        
    GEOJSON_FILE = "data/wiup_sultra.geojson"
    geojson_data = {"type": "FeatureCollection", "features": []}
    if os.path.exists(GEOJSON_FILE):
        try:
            with open(GEOJSON_FILE, "r", encoding="utf-8") as f:
                geojson_data = json.load(f)
        except Exception:
            pass

    template_path = "src/mangomap_template.html"
    if not os.path.exists(template_path):
        raise HTTPException(status_code=500, detail="Template peta tidak ditemukan")

    with open(template_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    wiup_json = json.dumps(geojson_data)
    vale_json = json.dumps(VALE_KONTRAK_KARYA)
    reserves_json = json.dumps(SULTRA_RESERVES_DB)

    html_content = html_content.replace("{{WIUP_GEOJSON}}", wiup_json)
    html_content = html_content.replace("{{VALE_GEOJSON}}", vale_json)
    html_content = html_content.replace("{{RESERVES_DB}}", reserves_json)

    return HTMLResponse(content=html_content)
