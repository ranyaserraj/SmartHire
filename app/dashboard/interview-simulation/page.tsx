"use client"

import { useState, useEffect } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import {
  Mic,
  MicOff,
  Send,
  Loader2,
  CheckCircle2,
  AlertCircle,
  Award,
  TrendingUp,
  TrendingDown,
  Lightbulb,
  ArrowLeft,
  Volume2,
  VolumeX,
} from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"
import { useSpeechRecognition } from "@/hooks/useSpeechRecognition"
import { useSpeechSynthesis } from "@/hooks/useSpeechSynthesis"

interface InterviewQuestion {
  question_id: number
  question_text: string
  skill_assessed: string
  difficulty: string
  expected_keywords?: string[]
}

interface InterviewSession {
  session_id: string
  job_title: string
  company: string
  questions: InterviewQuestion[]
  total_questions: number
}

interface AnswerEvaluation {
  question_id: number
  score: number
  feedback: string
  key_points_covered: string[]
  improvements: string[]
}

interface FinalEvaluation {
  session_id: string
  overall_score: number
  passed: boolean
  grade: string
  strengths: string[]
  weaknesses: string[]
  recommendations: string[]
  answers_evaluation: AnswerEvaluation[]
  completed_at: string
}

export default function InterviewSimulationPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const jobOfferId = searchParams.get("job_offer_id")

  const [loading, setLoading] = useState(false)
  const [sessionData, setSessionData] = useState<InterviewSession | null>(null)
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0)
  const [evaluation, setEvaluation] = useState<FinalEvaluation | null>(null)
  const [showResults, setShowResults] = useState(false)
  const [recordingTime, setRecordingTime] = useState(0)

  const {
    isListening,
    transcript,
    interimTranscript,
    finalTranscript,
    startListening,
    stopListening,
    resetTranscript,
    hasRecognitionSupport,
    error: speechError,
  } = useSpeechRecognition("fr-FR")

  const { speak, stop: stopSpeaking, isSpeaking, isSupported: isSpeechSupported } = useSpeechSynthesis()

  // Timer pour l'enregistrement
  useEffect(() => {
    let interval: NodeJS.Timeout | null = null
    if (isListening) {
      interval = setInterval(() => {
        setRecordingTime((prev) => prev + 1)
      }, 1000)
    } else {
      if (interval) clearInterval(interval)
    }
    return () => {
      if (interval) clearInterval(interval)
    }
  }, [isListening])

  useEffect(() => {
    if (speechError) {
      toast.error(speechError)
    }
  }, [speechError])

  // Lire automatiquement la question quand elle change
  useEffect(() => {
    if (sessionData && currentQuestionIndex >= 0) {
      const currentQuestion = sessionData.questions[currentQuestionIndex]
      if (currentQuestion && isSpeechSupported) {
        // Arrêter toute lecture en cours
        stopSpeaking()
        // Attendre un peu puis lire la question
        const timer = setTimeout(() => {
          speak(currentQuestion.question_text)
        }, 500)
        return () => clearTimeout(timer)
      }
    }
  }, [currentQuestionIndex, sessionData, isSpeechSupported])

  const startInterviewSession = async () => {
    if (!jobOfferId) {
      toast.error("❌ Aucune offre sélectionnée")
      return
    }

    setLoading(true)
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        router.push("/auth")
        return
      }

      const response = await fetch(API_ENDPOINTS.INTERVIEW_SIMULATION.START, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          job_offer_id: parseInt(jobOfferId),
          num_questions: 5,
        }),
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ detail: "Erreur inconnue" }))
        throw new Error(errorData.detail || `Erreur ${response.status}`)
      }

      const data = await response.json()
      setSessionData(data)
      toast.success("✅ Entretien démarré !")
    } catch (error) {
      console.error("Error starting interview:", error)
      toast.error(`❌ ${error instanceof Error ? error.message : "Erreur"}`, {
        duration: 10000,
      })
    } finally {
      setLoading(false)
    }
  }

  const handleStopRecording = () => {
    stopListening()
  }

  const handleSubmitAnswer = async () => {
    if (!finalTranscript.trim() || !sessionData) {
      toast.error("❌ Veuillez répondre à la question")
      return
    }

    setLoading(true)
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        return
      }

      const currentQuestion = sessionData.questions[currentQuestionIndex]

      // Soumettre directement le texte transcrit
      const response = await fetch(API_ENDPOINTS.INTERVIEW_SIMULATION.SUBMIT_ANSWER, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          session_id: sessionData.session_id,
          question_id: currentQuestion.question_id,
          answer_text: finalTranscript.trim(),
        }),
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ detail: "Erreur d'enregistrement" }))
        throw new Error(errorData.detail || `Erreur ${response.status}`)
      }

      toast.success("✅ Réponse enregistrée !")

      // Réinitialiser la transcription
      resetTranscript()
      setRecordingTime(0)

      // Passer à la question suivante
      if (currentQuestionIndex < sessionData.questions.length - 1) {
        setTimeout(() => {
          setCurrentQuestionIndex(currentQuestionIndex + 1)
        }, 1500)
      } else {
        // Dernière question, évaluer
        toast.info("🎯 Évaluation de votre entretien en cours...")
        // Attendre un peu pour s'assurer que la réponse est bien enregistrée
        setTimeout(async () => {
          await evaluateInterview()
        }, 1000)
      }
    } catch (error) {
      console.error("Error submitting answer:", error)
      toast.error(`❌ ${error instanceof Error ? error.message : "Erreur d'enregistrement"}`)
    } finally {
      setLoading(false)
    }
  }

  const evaluateInterview = async () => {
    if (!sessionData) return

    setLoading(true)
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        return
      }

      const response = await fetch(API_ENDPOINTS.INTERVIEW_SIMULATION.EVALUATE(sessionData.session_id), {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ detail: "Erreur d'évaluation" }))
        throw new Error(errorData.detail || `Erreur ${response.status}`)
      }

      const data = await response.json()
      setEvaluation(data)
      setShowResults(true)
      toast.success("✅ Évaluation terminée !")
    } catch (error) {
      console.error("Error evaluating interview:", error)
      toast.error(`❌ ${error instanceof Error ? error.message : "Erreur d'évaluation"}`)
    } finally {
      setLoading(false)
    }
  }

  const formatTime = (seconds: number): string => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, "0")}`
  }

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty.toLowerCase()) {
      case "junior":
        return "bg-green-100 text-green-700"
      case "intermediaire":
        return "bg-orange-100 text-orange-700"
      case "senior":
        return "bg-red-100 text-red-700"
      default:
        return "bg-gray-100 text-gray-700"
    }
  }

  const getGradeColor = (grade: string) => {
    if (grade.startsWith("A")) return "text-green-600"
    if (grade.startsWith("B")) return "text-blue-600"
    if (grade.startsWith("C")) return "text-orange-600"
    return "text-red-600"
  }

  // Affichage des résultats finaux
  if (showResults && evaluation) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="max-w-5xl mx-auto">
            <Button variant="ghost" className="mb-4" onClick={() => router.push("/dashboard")}>
              <ArrowLeft className="mr-2 h-4 w-4" />
              Retour au tableau de bord
            </Button>

            <Card className="mb-6">
              <CardHeader className="text-center">
                <div className="mx-auto mb-4">
                  {evaluation.passed ? (
                    <div className="w-20 h-20 rounded-full bg-green-100 flex items-center justify-center">
                      <CheckCircle2 className="h-12 w-12 text-green-600" />
                    </div>
                  ) : (
                    <div className="w-20 h-20 rounded-full bg-red-100 flex items-center justify-center">
                      <AlertCircle className="h-12 w-12 text-red-600" />
                    </div>
                  )}
                </div>
                <CardTitle className="text-3xl">
                  {evaluation.passed ? "🎉 Félicitations !" : "💪 Continuez à vous entraîner"}
                </CardTitle>
                <CardDescription>
                  {evaluation.passed
                    ? "Vous avez réussi l'entretien avec brio !"
                    : "Vous avez besoin de plus de préparation"}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="flex items-center justify-center gap-8 mb-6">
                  <div className="text-center">
                    <div className={`text-5xl font-bold ${getGradeColor(evaluation.grade)}`}>
                      {evaluation.grade}
                    </div>
                    <p className="text-sm text-gray-500 mt-1">Note</p>
                  </div>
                  <div className="text-center">
                    <div className="text-5xl font-bold text-blue-600">{evaluation.overall_score.toFixed(1)}</div>
                    <p className="text-sm text-gray-500 mt-1">Score sur 100</p>
                  </div>
                </div>

                <Progress value={evaluation.overall_score} className="h-3 mb-8" />

                <div className="grid md:grid-cols-2 gap-6 mb-6">
                  {/* Forces */}
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2 text-green-600">
                        <TrendingUp className="h-5 w-5" />
                        Points Forts
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ul className="space-y-2">
                        {evaluation.strengths.map((strength, idx) => (
                          <li key={idx} className="flex items-start gap-2">
                            <CheckCircle2 className="h-4 w-4 text-green-600 mt-0.5 flex-shrink-0" />
                            <span className="text-sm">{strength}</span>
                          </li>
                        ))}
                      </ul>
                    </CardContent>
                  </Card>

                  {/* Faiblesses */}
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2 text-orange-600">
                        <TrendingDown className="h-5 w-5" />
                        Axes d'Amélioration
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ul className="space-y-2">
                        {evaluation.weaknesses.map((weakness, idx) => (
                          <li key={idx} className="flex items-start gap-2">
                            <AlertCircle className="h-4 w-4 text-orange-600 mt-0.5 flex-shrink-0" />
                            <span className="text-sm">{weakness}</span>
                          </li>
                        ))}
                      </ul>
                    </CardContent>
                  </Card>
                </div>

                {/* Recommandations */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-blue-600">
                      <Lightbulb className="h-5 w-5" />
                      Recommandations
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <ul className="space-y-2">
                      {evaluation.recommendations.map((rec, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <span className="text-blue-600 font-bold mt-0.5">{idx + 1}.</span>
                          <span className="text-sm">{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>

                {/* Détail par question */}
                <div className="mt-6">
                  <h3 className="text-lg font-semibold mb-4">Détail par Question</h3>
                  <div className="space-y-4">
                    {evaluation.answers_evaluation.map((answer) => {
                      const question = sessionData?.questions.find((q) => q.question_id === answer.question_id)
                      return (
                        <Card key={answer.question_id}>
                          <CardContent className="pt-6">
                            <div className="flex items-center justify-between mb-2">
                              <Badge variant="outline">Question {answer.question_id}</Badge>
                              <Badge
                                className={
                                  answer.score >= 60 ? "bg-green-100 text-green-700" : "bg-red-100 text-red-700"
                                }
                              >
                                {answer.score.toFixed(0)}/100
                              </Badge>
                            </div>
                            <p className="font-medium mb-2">{question?.question_text}</p>
                            <p className="text-sm text-gray-600 mb-3">{answer.feedback}</p>
                            {answer.key_points_covered.length > 0 && (
                              <div className="text-sm">
                                <span className="font-medium text-green-600">✓ Points couverts: </span>
                                {answer.key_points_covered.join(", ")}
                              </div>
                            )}
                            {answer.improvements.length > 0 && (
                              <div className="text-sm mt-1">
                                <span className="font-medium text-orange-600">→ À améliorer: </span>
                                {answer.improvements.join(", ")}
                              </div>
                            )}
                          </CardContent>
                        </Card>
                      )
                    })}
                  </div>
                </div>

                <div className="flex gap-4 mt-8">
                  <Button onClick={() => router.push("/dashboard")} className="flex-1">
                    Retour au tableau de bord
                  </Button>
                  <Button onClick={() => window.location.reload()} variant="outline" className="flex-1">
                    Recommencer
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </DashboardLayout>
      </ProtectedRoute>
    )
  }

  // Affichage de l'entretien en cours
  if (sessionData) {
    const currentQuestion = sessionData.questions[currentQuestionIndex]
    const progress = ((currentQuestionIndex + 1) / sessionData.total_questions) * 100
    const hasTranscript = finalTranscript.trim().length > 0

    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="max-w-4xl mx-auto">
            <Button variant="ghost" className="mb-4" onClick={() => router.push("/dashboard")}>
              <ArrowLeft className="mr-2 h-4 w-4" />
              Quitter l'entretien
            </Button>

            <Card className="mb-6">
              <CardHeader>
                <div className="flex items-center justify-between mb-2">
                  <CardTitle>{sessionData.job_title}</CardTitle>
                  <Badge>{sessionData.company}</Badge>
                </div>
                <CardDescription>
                  Question {currentQuestionIndex + 1} sur {sessionData.total_questions}
                </CardDescription>
                <Progress value={progress} className="mt-4" />
              </CardHeader>
            </Card>

            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle className="text-2xl">Question {currentQuestion.question_id}</CardTitle>
                  <div className="flex items-center gap-2">
                    <Badge className={getDifficultyColor(currentQuestion.difficulty)}>
                      {currentQuestion.difficulty}
                    </Badge>
                    {isSpeaking && (
                      <Badge className="bg-blue-100 text-blue-700 animate-pulse">
                        <Volume2 className="h-3 w-3 mr-1" />
                        Lecture en cours...
                      </Badge>
                    )}
                  </div>
                </div>
                <CardDescription className="text-sm text-gray-500">
                  Compétence évaluée: {currentQuestion.skill_assessed}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="bg-blue-50 p-6 rounded-lg mb-6 relative">
                  <div className="flex items-start justify-between gap-4">
                    <p className="text-lg font-medium text-gray-900 flex-1">{currentQuestion.question_text}</p>
                    <div className="flex gap-2 flex-shrink-0">
                      {isSpeaking ? (
                        <Button
                          onClick={stopSpeaking}
                          variant="outline"
                          size="sm"
                          className="gap-2"
                        >
                          <VolumeX className="h-4 w-4" />
                          Arrêter la lecture
                        </Button>
                      ) : (
                        <Button
                          onClick={() => speak(currentQuestion.question_text)}
                          variant="outline"
                          size="sm"
                          className="gap-2"
                        >
                          <Volume2 className="h-4 w-4" />
                          Réécouter
                        </Button>
                      )}
                    </div>
                  </div>
                </div>

                {/* Contrôles de reconnaissance vocale */}
                <div className="space-y-4">
                  <div className="flex items-center justify-center gap-4">
                    {!isListening && !hasTranscript && (
                      <Button onClick={startListening} size="lg" className="gap-2">
                        <Mic className="h-5 w-5" />
                        Commencer à répondre
                      </Button>
                    )}

                    {isListening && (
                      <Button onClick={handleStopRecording} variant="destructive" size="lg" className="gap-2">
                        <MicOff className="h-5 w-5" />
                        Arrêter
                      </Button>
                    )}

                    {hasTranscript && !isListening && (
                      <div className="flex gap-2">
                        <Button onClick={startListening} variant="outline" size="lg" className="gap-2">
                          <Mic className="h-5 w-5" />
                          Continuer
                        </Button>
                        <Button onClick={handleSubmitAnswer} disabled={loading} size="lg" className="gap-2">
                          {loading ? (
                            <>
                              <Loader2 className="h-4 w-4 animate-spin" />
                              Envoi...
                            </>
                          ) : (
                            <>
                              <Send className="h-4 w-4" />
                              Envoyer ma réponse
                            </>
                          )}
                        </Button>
                      </div>
                    )}
                  </div>

                  {isListening && (
                    <div className="text-center">
                      <div className="flex items-center justify-center gap-2 mb-2">
                        <Volume2 className="h-6 w-6 text-red-600 animate-pulse" />
                        <div className="text-3xl font-bold text-red-600 animate-pulse">
                          {formatTime(recordingTime)}
                        </div>
                      </div>
                      <p className="text-sm text-gray-500">Écoute en cours... Parlez maintenant</p>
                    </div>
                  )}

                  {/* Affichage de la transcription en temps réel */}
                  {(isListening || hasTranscript) && (
                    <div className="bg-gray-50 p-4 rounded-lg min-h-[100px]">
                      <p className="text-sm font-medium text-gray-700 mb-2 flex items-center gap-2">
                        <Volume2 className="h-4 w-4" />
                        Votre réponse:
                      </p>
                      <div className="text-gray-900">
                        {finalTranscript && <span className="font-medium">{finalTranscript}</span>}
                        {interimTranscript && <span className="text-gray-400 italic"> {interimTranscript}</span>}
                        {!finalTranscript && !interimTranscript && (
                          <span className="text-gray-400 italic">
                            {isListening ? "Commencez à parler..." : "Aucune réponse enregistrée"}
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  {hasTranscript && !isListening && (
                    <div className="flex justify-center">
                      <Button
                        onClick={() => {
                          resetTranscript()
                          setRecordingTime(0)
                        }}
                        variant="outline"
                        size="sm"
                      >
                        Recommencer la réponse
                      </Button>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>
        </DashboardLayout>
      </ProtectedRoute>
    )
  }

  // Écran initial
  return (
    <ProtectedRoute>
      <DashboardLayout>
        <div className="max-w-3xl mx-auto">
          <Button variant="ghost" className="mb-4" onClick={() => router.push("/dashboard")}>
            <ArrowLeft className="mr-2 h-4 w-4" />
            Retour
          </Button>

          <Card>
            <CardHeader className="text-center">
              <Award className="h-16 w-16 text-blue-600 mx-auto mb-4" />
              <CardTitle className="text-3xl">Simulation d'Entretien</CardTitle>
              <CardDescription>
                Entraînez-vous à l'entretien pour cette offre avec notre assistant IA
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4 mb-6">
                {!hasRecognitionSupport && (
                  <div className="bg-red-50 border border-red-200 p-4 rounded-lg">
                    <div className="flex items-start gap-3">
                      <AlertCircle className="h-5 w-5 text-red-600 mt-0.5" />
                      <div>
                        <h3 className="font-semibold text-red-900 mb-1">Navigateur non compatible</h3>
                        <p className="text-sm text-red-800">
                          Votre navigateur ne supporte pas la reconnaissance vocale. Utilisez <strong>Chrome</strong>,{" "}
                          <strong>Edge</strong> ou <strong>Safari</strong>.
                        </p>
                      </div>
                    </div>
                  </div>
                )}

                <div className="bg-blue-50 p-4 rounded-lg">
                  <h3 className="font-semibold mb-2">📝 Comment ça marche ?</h3>
                  <ul className="text-sm space-y-1 text-gray-700">
                    <li>• 5 questions adaptées à l'offre d'emploi</li>
                    <li>• Répondez à voix haute (reconnaissance vocale GRATUITE)</li>
                    <li>• Transcription en temps réel pendant que vous parlez</li>
                    <li>• Évaluation automatique de vos réponses</li>
                    <li>• Feedback détaillé et score final</li>
                  </ul>
                </div>

                <div className="bg-green-50 p-4 rounded-lg border border-green-200">
                  <h3 className="font-semibold mb-2 flex items-center gap-2 text-green-800">
                    <CheckCircle2 className="h-4 w-4" />
                    100% GRATUIT !
                  </h3>
                  <p className="text-sm text-green-700">
                    Utilise la <strong>Web Speech API</strong> de votre navigateur - aucun coût, aucune inscription
                    externe requise !
                  </p>
                </div>

                <div className="bg-amber-50 p-4 rounded-lg">
                  <h3 className="font-semibold mb-2 flex items-center gap-2">
                    <AlertCircle className="h-4 w-4" />
                    Prérequis
                  </h3>
                  <ul className="text-sm space-y-1 text-gray-700">
                    <li>• Autorisez l'accès à votre microphone</li>
                    <li>• Trouvez un endroit calme</li>
                    <li>• Connexion internet (pour la reconnaissance vocale)</li>
                    <li>• Prévoyez 10-15 minutes</li>
                  </ul>
                </div>
              </div>

              <Button
                onClick={startInterviewSession}
                disabled={loading || !hasRecognitionSupport}
                className="w-full"
                size="lg"
              >
                {loading ? (
                  <>
                    <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                    Préparation...
                  </>
                ) : (
                  <>
                    <Award className="mr-2 h-5 w-5" />
                    Commencer l'entretien
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}
