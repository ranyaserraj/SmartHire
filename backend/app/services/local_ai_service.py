import json
import logging
from typing import Any, Dict, Optional, Tuple

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)


class LocalAIService:
    """
    Service HTTP pour interagir avec Ollama en local.
    Utilise httpx (async) et impose un format JSON pour faciliter le parsing.
    """

    def __init__(
        self,
        host: Optional[str] = None,
        model: Optional[str] = None,
        timeout: float = 180.0,  # 3 minutes pour les générations IA
    ):
        self.host = (host or settings.OLLAMA_HOST).rstrip("/")
        self.model = model or settings.LOCAL_AI_MODEL
        self.timeout = timeout

    async def check_health(self) -> Tuple[bool, Optional[str]]:
        """
        Vérifie si Ollama est accessible et si le modèle est installé.
        Retourne (is_accessible, error_message)
        - is_accessible: True si Ollama répond
        - error_message: Message d'erreur si problème, None sinon
        """
        try:
            health_url = f"{self.host}/api/tags"
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(health_url)
                if response.status_code != 200:
                    return False, f"Ollama répond avec le code {response.status_code}"
                
                # Vérifier si le modèle est installé
                data = response.json()
                models = data.get("models", [])
                model_names = [m.get("name", "") for m in models]
                
                # Vérifier avec et sans ":latest"
                model_found = self.model in model_names or f"{self.model}:latest" in model_names
                
                if not model_found:
                    return True, (
                        f"Le modèle '{self.model}' n'est pas installé. "
                        f"Installez-le avec: docker exec -it ollama ollama pull {self.model}"
                    )
                
                return True, None
        except httpx.ConnectError as e:
            return False, (
                f"Ollama n'est pas accessible à {self.host}. "
                f"Démarrez Ollama avec: docker run -d -p 11434:11434 --name ollama ollama/ollama"
            )
        except Exception as e:
            logger.warning("⚠️ Ollama non accessible: %s", e)
            return False, f"Erreur de connexion: {str(e)}"

    async def generate_json(self, prompt: str, model: Optional[str] = None) -> Dict[str, Any]:
        """
        Envoie un prompt à Ollama et retourne un JSON parsé.
        - prompt: instructions incluant un schéma JSON attendu
        - model: optionnel, sinon settings.LOCAL_AI_MODEL
        """
        target_model = model or self.model
        url = f"{self.host}/api/generate"

        payload: Dict[str, Any] = {
            "model": target_model,
            "prompt": prompt,
            "stream": False,
            # "format": "json" demande explicitement une réponse JSON (Ollama)
            "format": "json",
            "options": {
                "temperature": 0.4,
            },
        }

        logger.info("🧠 Appel Ollama | model=%s | url=%s", target_model, url)

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload)
        except httpx.ConnectError as e:
            logger.error("❌ Impossible de se connecter à Ollama à %s", self.host)
            raise RuntimeError(
                f"Ollama n'est pas accessible à {self.host}. "
                f"Vérifiez que Ollama est démarré: docker run -d -p 11434:11434 ollama/ollama"
            ) from e
        except httpx.RequestError as e:
            logger.error("❌ Erreur réseau vers Ollama: %s", e)
            raise RuntimeError(
                f"Erreur réseau vers Ollama ({self.host}): {str(e)}. "
                f"Vérifiez que le service Ollama est démarré et accessible."
            ) from e

        if response.status_code == 404:
            error_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
            error_msg = error_data.get("error", response.text[:300])
            if "not found" in error_msg.lower() or "model" in error_msg.lower():
                raise RuntimeError(
                    f"Le modèle '{target_model}' n'est pas installé dans Ollama. "
                    f"Installez-le avec: docker exec -it ollama ollama pull {target_model}"
                )
            raise RuntimeError(f"Ollama a répondu 404: {error_msg}")
        
        if response.status_code != 200:
            logger.error("❌ Ollama a répondu %s: %s", response.status_code, response.text[:300])
            raise RuntimeError(
                f"Ollama a répondu {response.status_code}: {response.text[:300]}"
            )

        try:
            data = response.json()
        except ValueError as e:
            logger.error("❌ Réponse non-JSON d'Ollama: %s", response.text[:300])
            raise RuntimeError("Réponse non-JSON d'Ollama") from e

        # Le champ `response` contient le texte du modèle.
        raw_content = data.get("response", "")
        if not raw_content:
            logger.error("❌ Réponse vide d'Ollama")
            raise RuntimeError("Réponse vide d'Ollama")

        try:
            parsed = json.loads(raw_content)
            return parsed
        except json.JSONDecodeError as e:
            logger.error("❌ Impossible de parser la réponse Ollama en JSON: %s", raw_content[:300])
            raise RuntimeError("Réponse Ollama non conforme au JSON attendu") from e


