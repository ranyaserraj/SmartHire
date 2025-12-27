"use client"

import { useState, useEffect } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Loader2, ArrowLeft, MessageSquare, Lightbulb, CheckCircle2, AlertCircle } from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

interface InterviewQuestion {
  skill: string
  question: string
  difficulty: string
  tips?: string
  key_points: string[]
}

interface InterviewPrepResponse {
  candidate_summary: string
  focus_areas: string[]
  questions: InterviewQuestion[]
}

export default function InterviewPrepPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const cvId = searchParams.get("cv_id")

  const [loading, setLoading] = useState(false)
  const [interviewData, setInterviewData] = useState<InterviewPrepResponse | null>(null)
  const [numQuestions, setNumQuestions] = useState(8)
  const [experienceLevel, setExperienceLevel] = useState<"junior" | "intermediaire" | "senior">("intermediaire")

  const generateInterview = async () => {
    if (!cvId) {
      toast.error("❌ Aucun CV sélectionné")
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

      const response = await fetch(API_ENDPOINTS.INTERVIEW_PREP.GENERATE, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          cv_id: parseInt(cvId),
          num_questions: numQuestions,
          experience_level: experienceLevel,
        }),
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ detail: "Erreur inconnue" }))
        const errorMessage = errorData.detail || `Erreur ${response.status}`
        
        // Message d'erreur amélioré pour Ollama
        if (response.status === 503 || errorMessage.includes("Ollama") || errorMessage.includes("modèle") || errorMessage.includes("model")) {
          // Le message d'erreur du backend est déjà détaillé, on l'utilise tel quel
          throw new Error(errorMessage)
        }
        
        throw new Error(errorMessage)
      }

      const data = await response.json()
      setInterviewData(data)
      toast.success("✅ Questions d'entretien générées avec succès!")
    } catch (error) {
      console.error("Error generating interview:", error)
      const errorMessage = error instanceof Error ? error.message : "Erreur lors de la génération des questions"
      
      // Afficher un toast avec le message d'erreur
      toast.error(`❌ ${errorMessage}`, {
        duration: 10000, // 10 secondes pour les erreurs importantes
      })
      
      // Si c'est une erreur Ollama, afficher aussi une alerte dans la page
      if (errorMessage.includes("Ollama")) {
        setInterviewData(null)
      }
    } finally {
      setLoading(false)
    }
  }

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty.toLowerCase()) {
      case "junior":
        return "bg-green-100 text-green-700 border-green-200"
      case "intermediaire":
        return "bg-blue-100 text-blue-700 border-blue-200"
      case "senior":
        return "bg-purple-100 text-purple-700 border-purple-200"
      default:
        return "bg-gray-100 text-gray-700 border-gray-200"
    }
  }

  // Note: generateInterview est appelé manuellement via le bouton

  return (
    <ProtectedRoute>
      <DashboardLayout>
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="flex items-center justify-between mb-8">
            <div className="flex items-center gap-4">
              <Button variant="ghost" onClick={() => router.push("/dashboard/cvs")}>
                <ArrowLeft className="mr-2 h-4 w-4" />
                Retour
              </Button>
              <div>
                <h1 className="text-3xl font-bold text-gray-900">Préparation à l'Entretien</h1>
                <p className="text-gray-600 mt-2">Questions personnalisées basées sur vos compétences</p>
              </div>
            </div>
          </div>

          {/* Configuration */}
          {!interviewData && (
            <Card className="mb-8">
              <CardHeader>
                <CardTitle>Configuration</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
                  <p className="text-sm text-blue-800">
                    ℹ️ <strong>Note:</strong> La génération peut prendre 1-2 minutes, surtout lors de la première utilisation.
                  </p>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="text-sm font-medium text-gray-700 mb-2 block">
                      Nombre de questions
                    </label>
                    <input
                      type="number"
                      min="1"
                      max="30"
                      value={numQuestions}
                      onChange={(e) => setNumQuestions(parseInt(e.target.value) || 8)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md"
                    />
                  </div>
                  <div>
                    <label className="text-sm font-medium text-gray-700 mb-2 block">
                      Niveau d'expérience
                    </label>
                    <select
                      value={experienceLevel}
                      onChange={(e) => setExperienceLevel(e.target.value as any)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md"
                    >
                      <option value="junior">Junior</option>
                      <option value="intermediaire">Intermédiaire</option>
                      <option value="senior">Senior</option>
                    </select>
                  </div>
                </div>
                <Button onClick={generateInterview} disabled={loading || !cvId}>
                  {loading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Génération en cours...
                    </>
                  ) : (
                    <>
                      <MessageSquare className="mr-2 h-4 w-4" />
                      Générer les questions
                    </>
                  )}
                </Button>
              </CardContent>
            </Card>
          )}

          {/* Loading State */}
          {loading && (
            <Card>
              <CardContent className="p-12">
                <div className="flex flex-col items-center justify-center">
                  <Loader2 className="h-12 w-12 text-blue-600 animate-spin mb-4" />
                  <p className="text-lg font-medium text-gray-900">Génération des questions en cours...</p>
                  <p className="text-sm text-gray-500 mt-2">⏳ Cela peut prendre 1-2 minutes, merci de patienter...</p>
                  <p className="text-xs text-gray-400 mt-1">L'IA locale analyse vos compétences et génère des questions personnalisées</p>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Interview Data */}
          {interviewData && !loading && (
            <div className="space-y-6">
              {/* Candidate Summary */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <MessageSquare className="h-5 w-5" />
                    Résumé du Profil
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-gray-700 leading-relaxed">{interviewData.candidate_summary}</p>
                </CardContent>
              </Card>

              {/* Focus Areas */}
              {interviewData.focus_areas && interviewData.focus_areas.length > 0 && (
                <Card>
                  <CardHeader>
                    <CardTitle>Zones de Focus</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="flex flex-wrap gap-2">
                      {interviewData.focus_areas.map((area, index) => (
                        <Badge key={index} variant="outline" className="text-sm">
                          {area}
                        </Badge>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Questions */}
              <div className="space-y-4">
                <h2 className="text-2xl font-bold text-gray-900">
                  Questions d'Entretien ({interviewData.questions.length})
                </h2>
                {interviewData.questions.map((q, index) => (
                  <Card key={index} className="border-l-4 border-l-blue-500">
                    <CardHeader>
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-2">
                            <Badge className={getDifficultyColor(q.difficulty)}>
                              {q.difficulty}
                            </Badge>
                            <Badge variant="outline">{q.skill}</Badge>
                          </div>
                          <CardTitle className="text-lg">{q.question}</CardTitle>
                        </div>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      {q.tips && (
                        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                          <div className="flex items-start gap-2">
                            <Lightbulb className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
                            <div>
                              <p className="font-medium text-blue-900 mb-1">💡 Conseils pour répondre</p>
                              <p className="text-sm text-blue-800">{q.tips}</p>
                            </div>
                          </div>
                        </div>
                      )}

                      {q.key_points && q.key_points.length > 0 && (
                        <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                          <div className="flex items-start gap-2">
                            <CheckCircle2 className="h-5 w-5 text-green-600 mt-0.5 flex-shrink-0" />
                            <div>
                              <p className="font-medium text-green-900 mb-2">✅ Points clés attendus</p>
                              <ul className="space-y-1">
                                {q.key_points.map((point, pointIndex) => (
                                  <li key={pointIndex} className="text-sm text-green-800 flex items-start gap-2">
                                    <span className="text-green-600 mt-1">•</span>
                                    <span>{point}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          </div>
                        </div>
                      )}
                    </CardContent>
                  </Card>
                ))}
              </div>

              {/* Regenerate Button */}
              <div className="flex justify-center pt-4">
                <Button onClick={generateInterview} disabled={loading} variant="outline">
                  {loading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Régénération...
                    </>
                  ) : (
                    "Régénérer les questions"
                  )}
                </Button>
              </div>
            </div>
          )}

          {/* No CV ID */}
          {!cvId && (
            <Card>
              <CardContent className="p-12">
                <div className="flex flex-col items-center justify-center text-center">
                  <AlertCircle className="h-16 w-16 text-gray-400 mb-4" />
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Aucun CV sélectionné</h3>
                  <p className="text-gray-500 mb-4">
                    Veuillez sélectionner un CV depuis la page "Mes CV" pour générer des questions d'entretien.
                  </p>
                  <Button onClick={() => router.push("/dashboard/cvs")}>
                    Voir mes CVs
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Ollama Error Info */}
          {!loading && !interviewData && cvId && (
            <Card className="border-yellow-200 bg-yellow-50">
              <CardContent className="p-6">
                <div className="flex items-start gap-3">
                  <AlertCircle className="h-5 w-5 text-yellow-600 mt-0.5 flex-shrink-0" />
                  <div>
                    <h3 className="font-semibold text-yellow-900 mb-2">Ollama n'est pas démarré</h3>
                    <p className="text-sm text-yellow-800 mb-3">
                      Pour générer des questions d'entretien, vous devez démarrer Ollama (IA locale).
                    </p>
                    <div className="bg-white rounded-lg p-4 text-sm font-mono text-gray-800 space-y-2">
                      <p className="font-semibold mb-2">Commandes à exécuter :</p>
                      <p>1. Démarrer Ollama :</p>
                      <code className="block bg-gray-100 p-2 rounded">docker run -d -p 11434:11434 --name ollama ollama/ollama</code>
                      <p className="mt-2">2. Télécharger le modèle :</p>
                      <code className="block bg-gray-100 p-2 rounded">docker exec -it ollama ollama pull llama3.1</code>
                      <p className="mt-2">3. Vérifier que c'est démarré :</p>
                      <code className="block bg-gray-100 p-2 rounded">docker ps | grep ollama</code>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}

