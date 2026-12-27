"""Start the two existing backend processes and public HTTP proxy together."""
import os
import signal
import subprocess
import time
from pathlib import Path
from urllib.request import urlopen

port = int(os.environ.get("PORT", "8080"))
assert 1 <= port <= 65535
public_demo = os.environ.get("INTELLIINSPECT_PUBLIC_DEMO", "0") == "1"
config = "/app/public-nginx.conf.template" if public_demo else "/app/nginx.conf.template"
Path("/etc/nginx/sites-available/default").write_text(Path(config).read_text().replace("__PORT__", str(port)))
processes = []
stopping = False

def stop(*_):
    global stopping
    stopping = True
    for proc in reversed(processes):
        if proc.poll() is None:
            proc.terminate()

signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)

def launch(args, cwd):
    proc = subprocess.Popen(args, cwd=cwd)
    processes.append(proc)
    return proc

try:
    ml = launch(["python", "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"], "/app/ml")
    dotnet = launch(["dotnet", "IntelliInspect.API.dll"], "/app/dotnet")
    for _ in range(120):
        if stopping or ml.poll() is not None or dotnet.poll() is not None:
            raise RuntimeError("Backend exited before readiness")
        try:
            urlopen("http://127.0.0.1:8000/health", timeout=2).close()
            # A 404 is a valid HTTP response from ASP.NET's listening socket.
            import socket
            with socket.create_connection(("127.0.0.1", 5000), timeout=2):
                pass
            break
        except OSError:
            time.sleep(1)
    else:
        raise RuntimeError("Backends did not become ready")
    launch(["nginx", "-g", "daemon off;"], "/app")
    while not stopping and all(proc.poll() is None for proc in processes):
        time.sleep(0.5)
    if not stopping:
        raise RuntimeError("A service process exited")
finally:
    stop()
    for proc in reversed(processes):
        try:
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
