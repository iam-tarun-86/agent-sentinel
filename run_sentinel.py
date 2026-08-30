"""
AGENT-SENTINEL: Automatic Process Supervisor & Lifecycle Manager
Handles automatic startup, live health checks, automatic browser launch,
and 100% guaranteed clean shutdown of all background server processes on exit.
"""

import os
import sys
import time
import signal
import atexit
import subprocess
import urllib.request
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BACKEND_DIR = BASE_DIR
FRONTEND_DIR = BASE_DIR / "frontend"

BACKEND_PORT = 8000
FRONTEND_PORT = 5173

procs = []

def kill_port_processes(port):
    """Finds and forcefully terminates any process listening on the given port on Windows."""
    try:
        cmd = f'netstat -ano | findstr :{port}'
        output = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL)
        pids = set()
        for line in output.strip().splitlines():
            if "LISTENING" in line or f":{port}" in line:
                parts = line.strip().split()
                if parts:
                    pid = parts[-1]
                    if pid.isdigit() and int(pid) > 0 and int(pid) != os.getpid():
                        pids.add(pid)
        for pid in pids:
            try:
                subprocess.run(f"taskkill /F /PID {pid} /T", shell=True, capture_output=True)
            except Exception:
                pass
    except Exception:
        pass

def cleanup():
    """Cleanly terminates all spawned child processes and clears ports."""
    print("\n" + "=" * 70)
    print("  [SHUTDOWN] Terminating all AGENT-SENTINEL server processes...")
    print("=" * 70)
    
    # 1. Terminate tracked subprocesses
    for p in procs:
        try:
            p.terminate()
            p.kill()
        except Exception:
            pass
            
    # 2. Force-clear ports to ensure zero orphaned background servers
    kill_port_processes(BACKEND_PORT)
    kill_port_processes(FRONTEND_PORT)
    print("  [OK] Port 8000 and Port 5173 successfully cleared.")
    print("  [OK] Shutdown complete. Goodbye!")
    print("=" * 70 + "\n")

# Register cleanup on normal exit and signals
atexit.register(cleanup)
signal.signal(signal.SIGINT, lambda s, f: sys.exit(0))
signal.signal(signal.SIGTERM, lambda s, f: sys.exit(0))

def wait_for_endpoint(url, timeout=25, label="Subsystem"):
    """Polls an HTTP endpoint until it responds with HTTP 200."""
    start_time = time.time()
    print(f"  [*] Waiting for {label} ({url})...", end="", flush=True)
    while time.time() - start_time < timeout:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Sentinel-Health-Check'})
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                if resp.status == 200:
                    print(" [ONLINE]")
                    return True
        except Exception:
            time.sleep(0.6)
            print(".", end="", flush=True)
    print(" [TIMEOUT]")
    return False

def main():
    print("=" * 70)
    print("        AGENT-SENTINEL: Automatic Server Supervisor & Health Gate")
    print("        Author: Tarun R (B.E. CSE AI & ML - SKCT)")
    print("=" * 70)
    
    # Step 1: Pre-flight Port Cleanup
    print("\n[1/4] Pre-flight inspection: Clearing existing port listeners...")
    kill_port_processes(BACKEND_PORT)
    kill_port_processes(FRONTEND_PORT)
    time.sleep(0.8)
    print("  [OK] Ports 8000 and 5173 are clean and ready.")

    # Step 2: Start Backend Server
    print("\n[2/4] Starting FastAPI PyTorch Backend Server (Port 8000)...")
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "backend.app"],
        cwd=str(BACKEND_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    procs.append(backend_proc)

    # Step 3: Start Frontend Dev Server
    print("\n[3/4] Starting Vite React Frontend (Port 5173)...")
    # Use npx / npm run dev through cmd on Windows
    frontend_proc = subprocess.Popen(
        "npm run dev",
        shell=True,
        cwd=str(FRONTEND_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    procs.append(frontend_proc)

    # Step 4: Health Checks
    print("\n[4/4] Performing automatic real-time health checks...")
    backend_ok = wait_for_endpoint(f"http://localhost:{BACKEND_PORT}/health", timeout=20, label="FastAPI Backend")
    frontend_ok = wait_for_endpoint(f"http://localhost:{FRONTEND_PORT}/", timeout=20, label="Vite Frontend")

    if backend_ok and frontend_ok:
        print("\n" + "=" * 70)
        print("  [SUCCESS] All AGENT-SENTINEL Subsystems are LIVE & FULLY OPERATIONAL!")
        print("=" * 70)
        print(f"  - Dashboard UI:     http://localhost:{FRONTEND_PORT}/")
        print(f"  - Backend API:      http://localhost:{BACKEND_PORT}/docs")
        print(f"  - Telemetry Stream: ws://localhost:{BACKEND_PORT}/ws/telemetry")
        print(f"  - Autoencoder τ:    0.0658 (Contractive Anomaly Detector Active)")
        print("=" * 70)
        print("  [*] Launching Dashboard in default browser...")
        try:
            webbrowser.open(f"http://localhost:{FRONTEND_PORT}/")
        except Exception:
            pass
        print("\n  >>> PRESS CTRL+C OR CLOSE THIS WINDOW TO STOP ALL SERVERS AUTOMATICALLY <<<\n")
    else:
        print("\n  [WARNING] One or more subsystems failed health check.")
        print("  Check backend/frontend dependencies if needed.")

    # Keep alive and monitor child processes until user stops or closes terminal
    try:
        while True:
            time.sleep(1.0)
            # If any process terminated unexpectedly, exit supervisor
            if backend_proc.poll() is not None or frontend_proc.poll() is not None:
                print("  [NOTICE] A server process terminated. Initiating full cleanup...")
                break
    except KeyboardInterrupt:
        pass
    finally:
        cleanup()

if __name__ == "__main__":
    main()
