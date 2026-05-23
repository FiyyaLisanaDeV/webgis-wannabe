import paramiko
import sys

def inspect():
    ip = "203.175.11.203"
    username = "root"
    password = "09Juli2016X"
    
    print(f"Connecting to VPS at {ip} as {username}...")
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(ip, username=username, password=password, timeout=10)
        print("[OK] Connected!")
        
        commands = [
            ("Directory content of /opt/minerba-esdm", "ls -la /opt/minerba-esdm || echo 'Directory /opt/minerba-esdm does not exist'"),
            ("Status of minerba-esdm.service", "systemctl status minerba-esdm.service || echo 'Service does not exist'"),
            ("Content of /etc/systemd/system/minerba-esdm.service", "cat /etc/systemd/system/minerba-esdm.service || echo 'Service file does not exist'"),
            ("Running Streamlit Processes", "ps aux | grep streamlit"),
            ("Fuser output for port 8501", "fuser 8501/tcp || echo 'No process on 8501'"),
            ("Active systemd services", "systemctl list-units --type=service | grep minerba || echo 'No matching services'")
        ]
        
        for name, cmd in commands:
            print(f"\n--- {name} ---")
            stdin, stdout, stderr = ssh.exec_command(cmd)
            out = stdout.read().decode('utf-8', errors='replace').strip()
            err = stderr.read().decode('utf-8', errors='replace').strip()
            if out:
                # print safely using ascii replacement to prevent windows shell print crashes
                print(out.encode('ascii', errors='replace').decode('ascii'))
            if err:
                print("Error:")
                print(err.encode('ascii', errors='replace').decode('ascii'))
                
        ssh.close()
    except Exception as e:
        print(f"[ERROR] failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    inspect()
