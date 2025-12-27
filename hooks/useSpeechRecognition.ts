/**
 * Hook personnalisé pour la reconnaissance vocale avec Web Speech API
 * 100% GRATUIT - Pas de coûts API !
 */
import { useState, useEffect, useRef, useCallback } from "react"

interface UseSpeechRecognitionReturn {
  isListening: boolean
  transcript: string
  interimTranscript: string
  finalTranscript: string
  startListening: () => void
  stopListening: () => void
  resetTranscript: () => void
  hasRecognitionSupport: boolean
  error: string | null
}

// Vérifier la compatibilité du navigateur
const isSpeechRecognitionSupported = () => {
  return (
    typeof window !== "undefined" &&
    ("SpeechRecognition" in window || "webkitSpeechRecognition" in window)
  )
}

export function useSpeechRecognition(language: string = "fr-FR"): UseSpeechRecognitionReturn {
  const [isListening, setIsListening] = useState(false)
  const [transcript, setTranscript] = useState("")
  const [interimTranscript, setInterimTranscript] = useState("")
  const [finalTranscript, setFinalTranscript] = useState("")
  const [error, setError] = useState<string | null>(null)

  const recognitionRef = useRef<any>(null)
  const hasRecognitionSupport = isSpeechRecognitionSupported()

  useEffect(() => {
    if (!hasRecognitionSupport) {
      setError("Votre navigateur ne supporte pas la reconnaissance vocale. Utilisez Chrome, Edge ou Safari.")
      return
    }

    // @ts-ignore
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    const recognition = new SpeechRecognition()

    // Configuration
    recognition.continuous = true // Continue d'écouter
    recognition.interimResults = true // Résultats en temps réel
    recognition.lang = language // Langue
    recognition.maxAlternatives = 1

    // Événement : Résultat de reconnaissance
    recognition.onresult = (event: any) => {
      let interim = ""
      let final = ""

      for (let i = event.resultIndex; i < event.results.length; i++) {
        const transcriptPart = event.results[i][0].transcript

        if (event.results[i].isFinal) {
          final += transcriptPart + " "
        } else {
          interim += transcriptPart
        }
      }

      setInterimTranscript(interim)

      if (final) {
        setFinalTranscript((prev) => prev + final)
        setTranscript((prev) => prev + final)
      }
    }

    // Événement : Erreur
    recognition.onerror = (event: any) => {
      console.error("Erreur de reconnaissance vocale:", event.error)

      switch (event.error) {
        case "no-speech":
          setError("Aucune voix détectée. Parlez plus fort.")
          break
        case "audio-capture":
          setError("Impossible d'accéder au microphone.")
          break
        case "not-allowed":
          setError("Permission microphone refusée. Autorisez l'accès dans les paramètres.")
          break
        case "network":
          setError("Erreur réseau. Vérifiez votre connexion internet.")
          break
        default:
          setError(`Erreur: ${event.error}`)
      }

      setIsListening(false)
    }

    // Événement : Fin de reconnaissance
    recognition.onend = () => {
      setIsListening(false)
    }

    // Événement : Début de reconnaissance
    recognition.onstart = () => {
      setError(null)
      setIsListening(true)
    }

    recognitionRef.current = recognition

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.stop()
      }
    }
  }, [language, hasRecognitionSupport])

  const startListening = useCallback(() => {
    if (!recognitionRef.current) {
      setError("Service de reconnaissance vocale non initialisé")
      return
    }

    try {
      setError(null)
      setInterimTranscript("")
      recognitionRef.current.start()
    } catch (err) {
      // Si déjà démarré, ne rien faire
      if (err instanceof Error && err.message.includes("already started")) {
        console.log("Reconnaissance déjà en cours")
      } else {
        console.error("Erreur au démarrage:", err)
        setError("Impossible de démarrer la reconnaissance vocale")
      }
    }
  }, [])

  const stopListening = useCallback(() => {
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop()
      } catch (err) {
        console.error("Erreur à l'arrêt:", err)
      }
    }
  }, [])

  const resetTranscript = useCallback(() => {
    setTranscript("")
    setInterimTranscript("")
    setFinalTranscript("")
    setError(null)
  }, [])

  return {
    isListening,
    transcript: transcript + interimTranscript, // Texte complet (final + interim)
    interimTranscript, // Texte en cours (grisé)
    finalTranscript, // Texte finalisé
    startListening,
    stopListening,
    resetTranscript,
    hasRecognitionSupport,
    error,
  }
}

