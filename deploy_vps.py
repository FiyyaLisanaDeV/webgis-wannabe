import paramiko
import os
import sys
import time

def deploy():
    ip = "203.175.11.203"
    username = "root"
    password = "09Juli2016X"
    remote_dir = "/root/esdm_scraper"
    
    print("==================================================")
    print("   AUTOMATED VPS DEPLOYMENT ENGINE (ANTIGRAVITY)")
    print("==================================================")
    print(f"Connecting to VPS at {ip} as {username}...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(ip, username=username, password=password, timeout=15)
        print("[OK] Connected to remote server!")
        
        # 1. Create remote folders
        print("\nCreating remote directories...")
        ssh.exec_command(f"mkdir -p {remote_dir}/src")
        time.sleep(1)
        
        # 2. Upload files via SFTP
        print("\nUploading project files via SFTP...")
        sftp = ssh.open_sftp()
        
        local_files = [
            ("requirements.txt", f"{remote_dir}/requirements.txt"),
            ("app.py", f"{remote_dir}/app.py"),
            ("webgis_app.py", f"{remote_dir}/webgis_app.py"),
            ("src/__init__.py", f"{remote_dir}/src/__init__.py"),
            ("src/presets.py", f"{remote_dir}/src/presets.py"),
            ("src/scraper.py", f"{remote_dir}/src/scraper.py"),
            ("src/utils.py", f"{remote_dir}/src/utils.py"),
            ("src/mangomap_template.html", f"{remote_dir}/src/mangomap_template.html")
        ]
        
        for local_p, remote_p in local_files:
            print(f" -> Uploading: {local_p} -> {remote_p}")
            sftp.put(local_p, remote_p)
            
        sftp.close()
        print("[OK] Upload completed successfully!")
        
        # 3. Install dependencies on VPS
        print("\nInstalling Python dependencies on VPS...")
        # Since Ubuntu may complain about externally managed environments, we can use --break-system-packages or install a venv.
        # Given it's a dedicated scraper VPS, --break-system-packages is standard and easiest for global deployment.
        cmd_install = f"pip3 install -r {remote_dir}/requirements.txt --break-system-packages"
        stdin, stdout, stderr = ssh.exec_command(cmd_install)
        
        # Stream logs in real-time
        for line in stdout:
            clean_line = line.strip().encode('ascii', errors='replace').decode('ascii')
            print(f" [pip3] {clean_line}")
        err = stderr.read().decode('utf-8', errors='replace').strip().encode('ascii', errors='replace').decode('ascii')
        if err:
            print(f" [pip3 warning/error] {err}")
            
        # 4. Check/kill existing Streamlit app running on port 8501 and 8502
        print("\nChecking for existing processes on ports 8501 and 8502...")
        ssh.exec_command("fuser -k 8501/tcp || true")
        ssh.exec_command("fuser -k 8502/tcp || true")
        time.sleep(1)
        
        # Ensure firewall port 8502 is allowed in UFW
        print("Ensuring port 8502/tcp is allowed in UFW firewall...")
        ssh.exec_command("ufw allow 8502/tcp && ufw reload")
        time.sleep(1)
        
        # 5. Launch Streamlit apps in background on VPS
        print("\nLaunching Streamlit Dashboard in the background on VPS (Port 8501)...")
        launch_cmd_8501 = f"nohup streamlit run {remote_dir}/app.py --server.port 8501 --server.address 0.0.0.0 > {remote_dir}/streamlit_8501.log 2>&1 &"
        ssh.exec_command(launch_cmd_8501)
        
        print("Launching Streamlit WebGIS in the background on VPS (Port 8502)...")
        launch_cmd_8502 = f"nohup streamlit run {remote_dir}/webgis_app.py --server.port 8502 --server.address 0.0.0.0 > {remote_dir}/streamlit_8502.log 2>&1 &"
        ssh.exec_command(launch_cmd_8502)
        time.sleep(4)
        
        # 6. Verify if processes are running
        stdin, stdout, stderr = ssh.exec_command("ps aux | grep streamlit | grep -v grep")
        ps_out = stdout.read().decode('utf-8').strip()
        
        if ps_out:
            print("[OK] Streamlit instances are successfully running in the background!")
            print(f"Process Details:\n{ps_out}")
            print("\n==================================================")
            print("[SUCCESS] DEPLOYMENT COMPLETED SUCCESSFULLY!")
            print(f"Dashboard: http://{ip}:8501")
            print(f"WebGIS: http://{ip}:8502")
            print("==================================================")
        else:
            print("[WARN] Streamlit processes not found in 'ps aux'. Checking log output...")
            stdin, stdout, stderr = ssh.exec_command(f"tail -n 20 {remote_dir}/streamlit_8501.log")
            print(f"8501 Log Tail:\n{stdout.read().decode('utf-8')}")
            stdin, stdout, stderr = ssh.exec_command(f"tail -n 20 {remote_dir}/streamlit_8502.log")
            print(f"8502 Log Tail:\n{stdout.read().decode('utf-8')}")
            
        ssh.close()
    except Exception as e:
        print(f"[ERROR] Deployment failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    deploy()
