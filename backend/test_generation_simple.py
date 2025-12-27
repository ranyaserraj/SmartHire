"""
Test de génération simple avec Ollama pour mesurer le temps
"""
import asyncio
import httpx
import json
import time

async def test_generation():
    url = "http://localhost:11434/api/generate"
    
    # Prompt très simple
    prompt = """
    Réponds en JSON avec ce format:
    {
        "message": "Test réussi",
        "status": "ok"
    }
    """
    
    payload = {
        "model": "llama3.2:3b",
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }
    
    print("🧪 Test de génération avec Ollama...")
    print(f"📍 URL: {url}")
    print(f"🤖 Modèle: llama3.1")
    print(f"⏱️  Démarrage...")
    
    start_time = time.time()
    
    try:
        async with httpx.AsyncClient(timeout=300.0) as client:  # 5 minutes
            response = await client.post(url, json=payload)
            
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                data = response.json()
                raw_content = data.get("response", "")
                print(f"\n✅ Génération réussie!")
                print(f"⏱️  Temps écoulé: {elapsed:.2f} secondes")
                print(f"📄 Réponse brute: {raw_content[:200]}...")
                
                # Parser le JSON
                try:
                    parsed = json.loads(raw_content)
                    print(f"✅ JSON parsé: {parsed}")
                except:
                    print(f"⚠️  JSON non parsable")
                
                return True, elapsed
            else:
                print(f"❌ Erreur HTTP {response.status_code}: {response.text[:200]}")
                return False, elapsed
                
    except httpx.ReadTimeout as e:
        elapsed = time.time() - start_time
        print(f"❌ Timeout après {elapsed:.2f} secondes")
        return False, elapsed
    except Exception as e:
        elapsed = time.time() - start_time
        print(f"❌ Erreur: {e}")
        return False, elapsed

if __name__ == "__main__":
    success, elapsed = asyncio.run(test_generation())
    print(f"\n{'='*60}")
    print(f"Résultat: {'✅ SUCCÈS' if success else '❌ ÉCHEC'}")
    print(f"Temps total: {elapsed:.2f} secondes")
    print(f"{'='*60}")
    
    if elapsed > 180:
        print(f"\n⚠️  ATTENTION: La génération a pris plus de 3 minutes!")
        print(f"   Timeout actuel du backend: 180 secondes")
        print(f"   Recommandation: Augmenter à au moins {int(elapsed + 30)} secondes")

