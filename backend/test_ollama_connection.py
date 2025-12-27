"""
Script de test pour vérifier la connexion à Ollama
"""
import asyncio
import httpx
from app.core.config import settings

async def test_ollama():
    print("=" * 60)
    print("🧪 TEST DE CONNEXION OLLAMA")
    print("=" * 60)
    print(f"📍 URL Ollama: {settings.OLLAMA_HOST}")
    print(f"🤖 Modèle: {settings.LOCAL_AI_MODEL}")
    print()
    
    # Test 1: Vérifier que l'API répond
    print("📡 Test 1: Vérification de l'API Ollama...")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{settings.OLLAMA_HOST}/api/tags")
            if response.status_code == 200:
                print("✅ API Ollama accessible!")
                data = response.json()
                models = data.get("models", [])
                print(f"📋 Modèles installés: {len(models)}")
                for model in models:
                    print(f"   - {model.get('name', 'N/A')}")
                if not models:
                    print("⚠️  Aucun modèle installé. Téléchargez llama3.1:")
                    print("   docker exec -it mystifying_tharp ollama pull llama3.1")
            else:
                print(f"❌ Erreur HTTP {response.status_code}")
    except httpx.ConnectError as e:
        print(f"❌ Impossible de se connecter à {settings.OLLAMA_HOST}")
        print(f"   Erreur: {e}")
        print()
        print("💡 Solutions possibles:")
        print("   1. Vérifiez que le conteneur Ollama est démarré:")
        print("      docker ps | grep ollama")
        print("   2. Vérifiez le port dans .env:")
        print(f"      OLLAMA_HOST={settings.OLLAMA_HOST}")
        print("   3. Sur Windows, essayez 'host.docker.internal' si le backend est dans Docker")
    except Exception as e:
        print(f"❌ Erreur: {e}")
    
    print()
    
    # Test 2: Test de génération simple
    print("📡 Test 2: Test de génération (si modèle disponible)...")
    try:
        from app.services.local_ai_service import LocalAIService
        ai_service = LocalAIService()
        
        is_healthy = await ai_service.check_health()
        if is_healthy:
            print("✅ Service Ollama opérationnel!")
            
            # Test simple
            test_prompt = """
            Tu es un assistant. Réponds en JSON avec ce format:
            {
                "status": "ok",
                "message": "Test réussi"
            }
            """
            
            try:
                result = await ai_service.generate_json(test_prompt)
                print("✅ Génération réussie!")
                print(f"📋 Réponse: {result}")
            except Exception as e:
                print(f"⚠️  Erreur lors de la génération: {e}")
                print("   (Le modèle est peut-être encore en téléchargement)")
        else:
            print("❌ Service Ollama non accessible")
    except Exception as e:
        print(f"❌ Erreur: {e}")

if __name__ == "__main__":
    asyncio.run(test_ollama())

