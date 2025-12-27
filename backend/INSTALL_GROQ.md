# ⚡ Installation Groq API (< 5 secondes de génération)

## 🎯 Groq : LLM Ultra-Rapide et Gratuit

Groq offre l'inférence LLM **la plus rapide au monde** grâce à leur processeur LPU™.

## 📋 Prérequis

- Compte Groq (gratuit)
- 5 minutes

## 🚀 Installation en 5 Étapes

### 1️⃣ Créer un compte Groq

1. Allez sur : https://console.groq.com
2. Cliquez sur **"Sign Up"**
3. Connectez-vous avec Google/GitHub

### 2️⃣ Obtenir une clé API

1. Dans le dashboard : https://console.groq.com/keys
2. Cliquez sur **"Create API Key"**
3. Copiez la clé (commence par `gsk_...`)

### 3️⃣ Installer la bibliothèque Python

```bash
cd backend
pip install groq
```

### 4️⃣ Configurer la clé API

**Option A : Fichier .env (RECOMMANDÉ)**
```bash
# backend/.env
GROQ_API_KEY=gsk_votre_clé_ici
GROQ_MODEL=llama-3.3-70b-versatile
USE_GROQ=true
```

**Option B : Variable d'environnement**
```bash
export GROQ_API_KEY=gsk_votre_clé_ici
```

### 5️⃣ Créer le service Groq

**Fichier : `backend/app/services/groq_service.py`**

```python
import json
import logging
from typing import Any, Dict, Optional

from groq import Groq

from app.core.config import settings

logger = logging.getLogger(__name__)


class GroqService:
    """
    Service pour interagir avec Groq API.
    Ultra-rapide (< 5 secondes) comparé à Ollama local (50+ secondes).
    """

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or getattr(settings, "GROQ_API_KEY", None)
        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY manquant. "
                "Obtenez-en une sur https://console.groq.com"
            )
        
        self.model = model or getattr(settings, "GROQ_MODEL", "llama-3.3-70b-versatile")
        self.client = Groq(api_key=self.api_key)

    async def generate_json(self, prompt: str) -> Dict[str, Any]:
        """
        Génère une réponse JSON structurée via Groq.
        
        Args:
            prompt: Instructions incluant schéma JSON attendu
            
        Returns:
            Dict contenant la réponse parsée
            
        Raises:
            RuntimeError: Si erreur API ou parsing JSON
        """
        logger.info("🚀 Appel Groq API | model=%s", self.model)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Tu es un expert en recrutement. Réponds UNIQUEMENT en JSON valide."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.4,
                max_tokens=2000,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            
            if not content:
                raise RuntimeError("Réponse vide de Groq")
            
            parsed = json.loads(content)
            logger.info("✅ Réponse Groq reçue | tokens=%s", response.usage.total_tokens)
            
            return parsed
            
        except json.JSONDecodeError as e:
            logger.error("❌ JSON invalide de Groq: %s", content[:300])
            raise RuntimeError(f"Réponse Groq non conforme au JSON attendu") from e
        except Exception as e:
            logger.error("❌ Erreur Groq API: %s", e)
            raise RuntimeError(f"Erreur Groq API: {str(e)}") from e

    async def check_health(self) -> tuple[bool, Optional[str]]:
        """
        Vérifie la connexion à Groq.
        
        Returns:
            (is_ok, error_message)
        """
        try:
            # Test simple
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=5
            )
            return True, None
        except Exception as e:
            return False, f"Groq non accessible: {str(e)}"
```

### 6️⃣ Modifier la configuration

**Fichier : `backend/app/core/config.py`**

```python
class Settings(BaseSettings):
    # ... autres configs ...
    
    # Local AI (Ollama)
    OLLAMA_HOST: str = "http://localhost:11434"
    LOCAL_AI_MODEL: str = "llama3.2:3b"
    
    # Groq API (Ultra-rapide)
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    USE_GROQ: bool = False  # Mettre True pour utiliser Groq
```

### 7️⃣ Adapter le générateur d'entretien

**Fichier : `backend/app/services/interview_generator.py`**

```python
from app.core.config import settings
from app.services.local_ai_service import LocalAIService
from app.services.groq_service import GroqService


class InterviewGenerator:
    def __init__(self, ai_service=None):
        if ai_service:
            self.ai_service = ai_service
        elif getattr(settings, "USE_GROQ", False):
            self.ai_service = GroqService()
            logger.info("🚀 Utilisation de Groq API (ultra-rapide)")
        else:
            self.ai_service = LocalAIService()
            logger.info("🐌 Utilisation de Ollama local")
```

---

## ✅ Test

```bash
cd backend
python -c "
import asyncio
from app.services.groq_service import GroqService

async def test():
    groq = GroqService()
    result = await groq.generate_json(
        'Génère {\"question\": \"test\"} en JSON'
    )
    print('✅ Groq fonctionne!', result)

asyncio.run(test())
"
```

---

## 📊 Performance Attendue

**Avant (Ollama local) :**
```
⏳ Génération... 47.3 secondes
```

**Après (Groq API) :**
```
⚡ Génération... 2.8 secondes (17x plus rapide!)
```

---

## 💰 Limites Gratuites

| Plan | Requêtes/Jour | Requêtes/Minute | Tokens/Minute |
|------|---------------|-----------------|---------------|
| **Gratuit** | 14,400 | 30 | 30,000 |

**Suffisant pour** : ~200 générations d'entretien/jour

---

## 🔒 Sécurité

- ✅ Groq est conforme SOC 2 Type II
- ✅ Les données ne sont pas utilisées pour entraîner les modèles
- ✅ Chiffrement HTTPS
- ⚠️ Les prompts sont envoyés au cloud (pas 100% privé)

---

## 🆚 Comparaison

| Critère | Ollama Local | Groq API |
|---------|--------------|----------|
| **Vitesse** | 50s | **3s** ⚡ |
| **Qualité** | ⭐⭐⭐⭐ | **⭐⭐⭐⭐⭐** |
| **Coût** | Gratuit | **Gratuit** |
| **Setup** | Docker | **API Key** |
| **Privacité** | **100%** | Cloud |
| **Internet** | ❌ | **✅ Requis** |

---

## 🎯 Prochaines Étapes

1. ✅ Créer compte Groq
2. ✅ Obtenir clé API
3. ✅ Ajouter au `.env`
4. ✅ Installer `pip install groq`
5. ✅ Créer `groq_service.py`
6. ✅ Modifier `interview_generator.py`
7. ✅ Tester
8. ✅ Profiter de la vitesse ! 🚀

**Besoin d'aide ? Créez une issue ou consultez la doc Groq :**
https://console.groq.com/docs

