import asyncio
import httpx

async def test():
    print("Test connexion Ollama...")
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get('http://localhost:11434/api/tags')
            print(f'✅ Status: {resp.status_code}')
            data = resp.json()
            print(f'✅ Models: {data}')
            return True
    except Exception as e:
        print(f'❌ Erreur: {e}')
        return False

if __name__ == "__main__":
    result = asyncio.run(test())
    print(f"\nRésultat: {'OK' if result else 'ERREUR'}")

