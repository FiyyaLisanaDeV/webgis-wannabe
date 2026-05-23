import paramiko
import sys

def test_ssh():
    ip = "203.175.11.203"
    username = "root"
    password = "09Juli2016X"
    
    print(f"Connecting to VPS at {ip} as {username}...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(ip, username=username, password=password, timeout=10)
        print("[OK] SSH connection successful!")
        
        commands = [
            ("Operating System", "uname -a && cat /etc/os-release | grep PRETTY_NAME"),
            ("Python Version", "python3 --version || python --version"),
            ("Pip Version", "pip3 --version || pip --version"),
            ("Network connectivity to ESDM Geoportal", "curl -I -s --connect-timeout 5 https://geoportal.esdm.go.id/ | head -n 1"),
            ("Network connectivity to ESDM Minerba", "curl -I -s --connect-timeout 5 https://momi.minerba.esdm.go.id/ | head -n 1")
        ]
        
        for name, cmd in commands:
            print(f"\nRunning check: {name}...")
            stdin, stdout, stderr = ssh.exec_command(cmd)
            out = stdout.read().decode('utf-8').strip()
            err = stderr.read().decode('utf-8').strip()
            if out:
                print(f"Stdout:\n{out}")
            if err:
                print(f"Stderr:\n{err}")
                
        ssh.close()
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_ssh()
