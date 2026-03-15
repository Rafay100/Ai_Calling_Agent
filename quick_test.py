"""Quick test to start server and test"""
import subprocess
import time
import httpx

print("Starting server...")
proc = subprocess.Popen(
    ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True
)

# Wait for server to start
time.sleep(5)

print("\nTesting endpoints...")
try:
    with httpx.Client() as client:
        # Test health
        r = client.get("http://localhost:8000/health", timeout=5)
        print(f"✅ Health: {r.status_code} - {r.json()}")
        
        # Test analytics
        r = client.get("http://localhost:8000/api/analytics", timeout=10)
        print(f"{'✅' if r.status_code == 200 else '❌'} Analytics: {r.status_code}")
        if r.status_code == 200:
            print(f"   Response: {r.json()}")
        else:
            print(f"   Error: {r.text[:200]}")
        
        # Test call list
        r = client.get("http://localhost:8000/api/call", timeout=10)
        print(f"{'✅' if r.status_code == 200 else '❌'} Call List: {r.status_code}")
        if r.status_code == 200:
            print(f"   Response: {r.json()}")
        else:
            print(f"   Error: {r.text[:200]}")
            
except Exception as e:
    print(f"❌ Error: {e}")
finally:
    proc.terminate()
    print("\nServer stopped.")
