/**
 * Hook personnalisé pour la synthèse vocale (Text-to-Speech)
 * 100% GRATUIT - Web Speech API
 */
import { useState, useEffect, useCallback } from "react"

interface UseSpeechSynthesisReturn {
  speak: (text: string) => void
  stop: () => void
  isSpeaking: boolean
  isSupported: boolean
  voices: SpeechSynthesisVoice[]
  selectedVoice: SpeechSynthesisVoice | null
  setSelectedVoice: (voice: SpeechSynthesisVoice | null) => void
}

export function useSpeechSynthesis(): UseSpeechSynthesisReturn {
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([])
  const [selectedVoice, setSelectedVoice] = useState<SpeechSynthesisVoice | null>(null)

  const isSupported = typeof window !== "undefined" && "speechSynthesis" in window

  // Charger les voix disponibles
  useEffect(() => {
    if (!isSupported) return

    const loadVoices = () => {
      const availableVoices = window.speechSynthesis.getVoices()
      setVoices(availableVoices)

      // Sélectionner automatiquement une voix française
      const frenchVoice = availableVoices.find((voice) => voice.lang.startsWith("fr"))
      if (frenchVoice && !selectedVoice) {
        setSelectedVoice(frenchVoice)
      }
    }

    loadVoices()

    // Les voix peuvent se charger de manière asynchrone
    if (window.speechSynthesis.onvoiceschanged !== undefined) {
      window.speechSynthesis.onvoiceschanged = loadVoices
    }

    return () => {
      window.speechSynthesis.cancel()
    }
  }, [isSupported])

  const speak = useCallback(
    (text: string) => {
      if (!isSupported) {
        console.warn("Speech Synthesis not supported")
        return
      }

      // Arrêter toute lecture en cours
      window.speechSynthesis.cancel()

      const utterance = new SpeechSynthesisUtterance(text)

      // Configurer la voix
      if (selectedVoice) {
        utterance.voice = selectedVoice
      }

      // Configuration
      utterance.rate = 0.9 // Vitesse (0.1 - 10, 1 = normal)
      utterance.pitch = 1.0 // Tonalité (0 - 2, 1 = normal)
      utterance.volume = 1.0 // Volume (0 - 1)
      utterance.lang = "fr-FR" // Langue

      // Événements
      utterance.onstart = () => {
        setIsSpeaking(true)
      }

      utterance.onend = () => {
        setIsSpeaking(false)
      }

      utterance.onerror = (event) => {
        // Ignorer l'erreur "interrupted" qui est normale quand on passe à la question suivante
        if (event.error !== 'interrupted' && event.error !== 'canceled') {
          console.error("Speech synthesis error:", event.error)
        }
        setIsSpeaking(false)
      }

      // Lire le texte
      window.speechSynthesis.speak(utterance)
    },
    [isSupported, selectedVoice]
  )

  const stop = useCallback(() => {
    if (!isSupported) return
    window.speechSynthesis.cancel()
    setIsSpeaking(false)
  }, [isSupported])

  return {
    speak,
    stop,
    isSpeaking,
    isSupported,
    voices,
    selectedVoice,
    setSelectedVoice,
  }
}

