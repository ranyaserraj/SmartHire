"""
Service de transcription audio avec Whisper (OpenAI)
"""
import logging
import os
from typing import Tuple, Optional
from pathlib import Path

from openai import OpenAI, OpenAIError

from app.core.config import settings

logger = logging.getLogger(__name__)


class WhisperService:
    """Service pour la transcription audio avec Whisper"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialise le service Whisper
        
        Args:
            api_key: Clé API OpenAI (utilise settings.OPENAI_API_KEY par défaut)
        """
        self.api_key = api_key or settings.OPENAI_API_KEY
        
        if not self.api_key:
            logger.warning("⚠️ OPENAI_API_KEY non configurée. Le service Whisper ne sera pas disponible.")
            self.client = None
        else:
            self.client = OpenAI(api_key=self.api_key)
    
    def is_available(self) -> Tuple[bool, Optional[str]]:
        """
        Vérifie si le service Whisper est disponible
        
        Returns:
            (disponible, message_erreur)
        """
        if not self.api_key:
            return False, (
                "Clé API OpenAI non configurée. "
                "Ajoutez OPENAI_API_KEY dans votre fichier .env"
            )
        
        if not self.client:
            return False, "Client OpenAI non initialisé"
        
        return True, None
    
    async def transcribe_audio(
        self,
        audio_file_path: str,
        language: str = "fr",
        temperature: float = 0.0
    ) -> Tuple[str, Optional[str]]:
        """
        Transcrit un fichier audio en texte
        
        Args:
            audio_file_path: Chemin vers le fichier audio
            language: Langue de l'audio (fr, en, ar, etc.)
            temperature: Température pour le modèle (0.0-1.0)
        
        Returns:
            (transcription, erreur)
        """
        is_available, error = self.is_available()
        if not is_available:
            return "", error
        
        try:
            # Vérifier que le fichier existe
            if not os.path.exists(audio_file_path):
                return "", f"Fichier audio introuvable: {audio_file_path}"
            
            logger.info(f"🎤 Transcription audio: {audio_file_path} (langue: {language})")
            
            # Ouvrir et transcrire le fichier
            with open(audio_file_path, "rb") as audio_file:
                transcription = self.client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language=language,
                    temperature=temperature,
                    response_format="text"
                )
            
            transcription_text = transcription.strip() if isinstance(transcription, str) else transcription.text.strip()
            
            logger.info(f"✅ Transcription réussie: {len(transcription_text)} caractères")
            return transcription_text, None
            
        except OpenAIError as e:
            error_msg = f"Erreur OpenAI lors de la transcription: {str(e)}"
            logger.error(f"❌ {error_msg}")
            return "", error_msg
        
        except Exception as e:
            error_msg = f"Erreur inattendue lors de la transcription: {str(e)}"
            logger.exception(error_msg)
            return "", error_msg
    
    async def transcribe_audio_from_bytes(
        self,
        audio_bytes: bytes,
        filename: str = "audio.webm",
        language: str = "fr"
    ) -> Tuple[str, Optional[str]]:
        """
        Transcrit des bytes audio directement
        
        Args:
            audio_bytes: Contenu audio en bytes
            filename: Nom du fichier (avec extension)
            language: Langue de l'audio
        
        Returns:
            (transcription, erreur)
        """
        is_available, error = self.is_available()
        if not is_available:
            return "", error
        
        try:
            logger.info(f"🎤 Transcription audio depuis bytes ({len(audio_bytes)} bytes)")
            
            # Créer un objet fichier temporaire en mémoire
            from io import BytesIO
            audio_file = BytesIO(audio_bytes)
            audio_file.name = filename
            
            transcription = self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                language=language,
                temperature=0.0,
                response_format="text"
            )
            
            transcription_text = transcription.strip() if isinstance(transcription, str) else transcription.text.strip()
            
            logger.info(f"✅ Transcription réussie: {len(transcription_text)} caractères")
            return transcription_text, None
            
        except OpenAIError as e:
            error_msg = f"Erreur OpenAI lors de la transcription: {str(e)}"
            logger.error(f"❌ {error_msg}")
            return "", error_msg
        
        except Exception as e:
            error_msg = f"Erreur inattendue lors de la transcription: {str(e)}"
            logger.exception(error_msg)
            return "", error_msg

