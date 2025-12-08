"""Script de test pour vérifier la configuration CORS"""
import requests

# Test de la requête OPTIONS (preflight)
print("Testing CORS preflight (OPTIONS)...")
try:
    response = requests.options(
        "http://localhost:8000/api/v1/cvs/upload",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type"
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Headers:")
    for key, value in response.headers.items():
        if "access-control" in key.lower() or "cors" in key.lower():
            print(f"  {key}: {value}")
    
    if "Access-Control-Allow-Origin" in response.headers:
        print("✅ CORS headers present!")
    else:
        print("❌ CORS headers missing!")
        
except requests.exceptions.ConnectionError:
    print("❌ Backend server is not running!")
    print("Please start the server with: uvicorn app.main:app --reload --port 8000")
except Exception as e:
    print(f"❌ Error: {e}")

