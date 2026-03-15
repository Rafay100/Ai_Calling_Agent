"""Direct API test without curl"""
import httpx
import asyncio

async def test_api():
    async with httpx.AsyncClient() as client:
        print("=== Testing Health ===")
        r = await client.get("http://localhost:8000/health")
        print(f"Health: {r.status_code} - {r.json()}")
        
        print("\n=== Testing Analytics ===")
        try:
            r = await client.get("http://localhost:8000/api/analytics", timeout=10.0)
            print(f"Analytics: {r.status_code}")
            if r.status_code == 200:
                print(f"Response: {r.json()}")
            else:
                print(f"Error: {r.text}")
        except Exception as e:
            print(f"Error: {e}")
        
        print("\n=== Testing Call List ===")
        try:
            r = await client.get("http://localhost:8000/api/call", timeout=10.0)
            print(f"Call List: {r.status_code}")
            if r.status_code == 200:
                print(f"Response: {r.json()}")
            else:
                print(f"Error: {r.text}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_api())
