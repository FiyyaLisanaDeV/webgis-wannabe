import paramiko
import sys
import time

def deploy():
    ip = "203.175.11.203"
    username = "root"
    password = "09Juli2016X"
    remote_dir = "/opt/minerba-esdm"
    
    print("==================================================")
    print("   AUTOMATED VPS DEPLOYMENT ENGINE (REAL ENVIRONMENT)")
    print("==================================================")
    print(f"Connecting to VPS at {ip} as {username}...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(ip, username=username, password=password, timeout=15)
        print("[OK] Connected to remote server!")
        
        # 1. Create remote folders if they don't exist
        print("\nChecking remote directory structure...")
        ssh.exec_command(f"mkdir -p {remote_dir}/src")
        time.sleep(1)
        
        # 2. Upload files via SFTP
        print("\nUploading project files via SFTP...")
        sftp = ssh.open_sftp()
        
        local_files = [
            ("requirements.txt", f"{remote_dir}/requirements.txt"),
            ("app.py", f"{remote_dir}/app.py"),
            ("webgis_app.py", f"{remote_dir}/webgis_app.py"),
            ("fastapi_app.py", f"{remote_dir}/fastapi_app.py"),
            ("src/__init__.py", f"{remote_dir}/src/__init__.py"),
            ("src/presets.py", f"{remote_dir}/src/presets.py"),
            ("src/scraper.py", f"{remote_dir}/src/scraper.py"),
            ("src/utils.py", f"{remote_dir}/src/utils.py"),
            ("src/login.html", f"{remote_dir}/src/login.html"),
            ("src/mangomap_template.html", f"{remote_dir}/src/mangomap_template.html")
        ]
        
        for local_p, remote_p in local_files:
            print(f" -> Uploading: {local_p} -> {remote_p}")
            sftp.put(local_p, remote_p)
            
        sftp.close()
        print("[OK] Upload completed successfully!")
        
        # 3. Install dependencies inside the virtual environment
        print("\nInstalling/updating dependencies in venv...")
        cmd_install = f"{remote_dir}/venv/bin/pip install -r {remote_dir}/requirements.txt"
        stdin, stdout, stderr = ssh.exec_command(cmd_install)
        
        # Stream logs in real-time
        for line in stdout:
            clean_line = line.strip().encode('ascii', errors='replace').decode('ascii')
            print(f" [pip] {clean_line}")
        err = stderr.read().decode('utf-8', errors='replace').strip().encode('ascii', errors='replace').decode('ascii')
        if err:
            print(f" [pip notice/warning] {err}")
            
        # 4. Setup systemd service for WebGIS (port 8502) and restart both
        print("\nConfiguring systemd service for WebGIS on port 8502...")
        service_webgis_cmd = f"""cat << 'EOF' > /etc/systemd/system/minerba-webgis.service
[Unit]
Description=Minerba WebGIS ESDM Sultra
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={remote_dir}
Environment="PATH={remote_dir}/venv/bin"
ExecStart={remote_dir}/venv/bin/uvicorn fastapi_app:app --host 0.0.0.0 --port 8502
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF
"""
        ssh.exec_command(service_webgis_cmd)
        time.sleep(1)
        
        ssh.exec_command("systemctl daemon-reload")
        time.sleep(1)
        ssh.exec_command("systemctl enable minerba-webgis.service")
        time.sleep(1)
        
        # Ensure firewall port 8502 is allowed in UFW
        print("Ensuring port 8502/tcp is allowed in UFW firewall...")
        ssh.exec_command("ufw allow 8502/tcp && ufw reload")
        time.sleep(1)
        
        print("Restarting systemd service: minerba-esdm.service...")
        ssh.exec_command("systemctl restart minerba-esdm.service")
        time.sleep(2)
        
        print("Restarting systemd service: minerba-webgis.service...")
        ssh.exec_command("systemctl restart minerba-webgis.service")
        time.sleep(4)
        
        # 5. Verify systemd service status
        print("\nVerifying service running status...")
        stdin, stdout, stderr = ssh.exec_command("systemctl status minerba-esdm.service")
        status_out_esdm = stdout.read().decode('utf-8', errors='replace').strip().encode('ascii', errors='replace').decode('ascii')
        
        stdin, stdout, stderr = ssh.exec_command("systemctl status minerba-webgis.service")
        status_out_webgis = stdout.read().decode('utf-8', errors='replace').strip().encode('ascii', errors='replace').decode('ascii')
        
        print("\n--- minerba-esdm.service Status ---")
        print(status_out_esdm)
        print("\n--- minerba-webgis.service Status ---")
        print(status_out_webgis)
        
        # 6. Verify ports 8501 & 8502 are active
        stdin, stdout, stderr = ssh.exec_command("fuser 8501/tcp")
        port_out_8501 = stdout.read().decode('utf-8', errors='replace').strip()
        
        stdin, stdout, stderr = ssh.exec_command("fuser 8502/tcp")
        port_out_8502 = stdout.read().decode('utf-8', errors='replace').strip()
        
        if port_out_8501 and port_out_8502:
            print(f"\n[OK] Port 8501 is active with PID: {port_out_8501}!")
            print(f"[OK] Port 8502 is active with PID: {port_out_8502}!")
            print("\n==================================================")
            print("[SUCCESS] DEPLOYMENT COMPLETED SUCCESSFULLY!")
            print(f"Scraper Dashboard (Port 8501): http://{ip}:8501")
            print(f"WebGIS Spatial Portal (Port 8502): http://{ip}:8502")
            print("==================================================")
        else:
            if not port_out_8501:
                print("\n[WARN] Port 8501 is not active yet.")
            if not port_out_8502:
                print("\n[WARN] Port 8502 is not active yet.")
                
            print("\nChecking logs for troubleshooting...")
            stdin, stdout, stderr = ssh.exec_command("journalctl -u minerba-esdm.service -n 15")
            print(f"\n--- minerba-esdm.service Log Tail ---\n{stdout.read().decode('utf-8', errors='replace').strip()}")
            
            stdin, stdout, stderr = ssh.exec_command("journalctl -u minerba-webgis.service -n 15")
            print(f"\n--- minerba-webgis.service Log Tail ---\n{stdout.read().decode('utf-8', errors='replace').strip()}")
            
        ssh.close()
    except Exception as e:
        print(f"[ERROR] Deployment failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    deploy()
