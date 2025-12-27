"use client"

import { useState, useEffect } from "react"
import { useParams, useRouter } from "next/navigation"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { Separator } from "@/components/ui/separator"
import { 
  Loader2, 
  ArrowLeft,
  Building2,
  Calendar,
  Clock,
  Trophy,
  CheckCircle2,
  XCircle,
  MessageSquare,
  Target,
  TrendingUp,
  AlertCircle
} from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

interface QuestionAnswer {
  question: string
  reponse: string
  score: number
  feedback: string
  key_points_covered?: string[]
  improvements?: string[]
}

interface InterviewDetail {
  id: number
  job_title: string | null
  company_name: string | null
  session_id: string
  score_global: number
  total_questions: number
  questions_answered: number
  points_forts: string[] | null
  axes_amelioration: string[] | null
  competences_demontrees: string[] | null
  questions_reponses: QuestionAnswer[] | null
  recommandations: string | null
  duree_entretien_minutes: number | null
  created_at: string
}

function InterviewDetailPage() {
  const params = useParams()
  const router = useRouter()
  const interviewId = params.id as string
  
  const [loading, setLoading] = useState(true)
  const [interview, setInterview] = useState<InterviewDetail | null>(null)

  useEffect(() => {
    loadInterviewDetail()
  }, [interviewId])

  const loadInterviewDetail = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        router.push("/auth")
        return
      }

      const response = await fetch(
        API_ENDPOINTS.HISTORY.GET_INTERVIEW(parseInt(interviewId)),
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      )

      if (response.ok) {
        const data = await response.json()
        setInterview(data)
      } else {
        toast.error("❌ Erreur lors du chargement")
        router.push("/dashboard/history")
      }
    } catch (error) {
      console.error("Error loading interview detail:", error)
      toast.error("❌ Erreur lors du chargement")
    } finally {
      setLoading(false)
    }
  }

  const getScoreColor = (score: number) => {
    if (score >= 80) return "text-green-600"
    if (score >= 60) return "text-blue-600"
    if (score >= 40) return "text-yellow-600"
    return "text-red-600"
  }

  const getScoreBadge = (score: number) => {
    if (score >= 80) return <Badge className="bg-green-500">Excellent</Badge>
    if (score >= 60) return <Badge className="bg-blue-500">Bien</Badge>
    if (score >= 40) return <Badge className="bg-yellow-500">Moyen</Badge>
    return <Badge className="bg-red-500">Faible</Badge>
  }

  if (loading) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="flex items-center justify-center min-h-screen">
            <Loader2 className="h-8 w-8 animate-spin" />
          </div>
        </DashboardLayout>
      </ProtectedRoute>
    )
  }

  if (!interview) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="container mx-auto py-8">
            <p>Entretien introuvable</p>
          </div>
        </DashboardLayout>
      </ProtectedRoute>
    )
  }

  return (
    <ProtectedRoute>
      <DashboardLayout>
        <div className="container mx-auto py-8 px-4 max-w-6xl">
          <Button
            variant="ghost"
            onClick={() => router.push("/dashboard/history")}
            className="mb-6"
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Retour à l'historique
          </Button>

          {/* En-tête */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold mb-2">{interview.job_title || "Entretien"}</h1>
            <div className="flex flex-wrap gap-4 text-sm text-muted-foreground">
              {interview.company_name && (
                <div className="flex items-center gap-2">
                  <Building2 className="h-4 w-4" />
                  {interview.company_name}
                </div>
              )}
              <div className="flex items-center gap-2">
                <Calendar className="h-4 w-4" />
                {new Date(interview.created_at).toLocaleDateString("fr-FR")}
              </div>
              {interview.duree_entretien_minutes && (
                <div className="flex items-center gap-2">
                  <Clock className="h-4 w-4" />
                  {Math.round(interview.duree_entretien_minutes)} minutes
                </div>
              )}
            </div>
          </div>

          {/* Score global */}
          <Card className="mb-6">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Trophy className="h-5 w-5" />
                Résultat Global
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between mb-4">
                <div>
                  <p className={`text-5xl font-bold ${getScoreColor(interview.score_global)}`}>
                    {interview.score_global.toFixed(1)}%
                  </p>
                  <p className="text-sm text-muted-foreground mt-2">
                    {interview.questions_answered} / {interview.total_questions} questions répondues
                  </p>
                </div>
                <div className="text-right">
                  {getScoreBadge(interview.score_global)}
                </div>
              </div>
              <Progress value={interview.score_global} className="h-3" />
            </CardContent>
          </Card>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
            {/* Points forts */}
            {interview.points_forts && interview.points_forts.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-green-600">
                    <CheckCircle2 className="h-5 w-5" />
                    Points Forts
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-2">
                    {interview.points_forts.map((point, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <CheckCircle2 className="h-4 w-4 text-green-600 mt-1 flex-shrink-0" />
                        <span className="text-sm">{point}</span>
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            )}

            {/* Axes d'amélioration */}
            {interview.axes_amelioration && interview.axes_amelioration.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-orange-600">
                    <AlertCircle className="h-5 w-5" />
                    Axes d'Amélioration
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-2">
                    {interview.axes_amelioration.map((axe, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <AlertCircle className="h-4 w-4 text-orange-600 mt-1 flex-shrink-0" />
                        <span className="text-sm">{axe}</span>
                      </li>
                    ))}
                  </ul>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Compétences démontrées */}
          {interview.competences_demontrees && interview.competences_demontrees.length > 0 && (
            <Card className="mb-6">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Target className="h-5 w-5" />
                  Compétences Démontrées
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex flex-wrap gap-2">
                  {interview.competences_demontrees.map((comp, idx) => (
                    <Badge key={idx} variant="secondary">
                      {comp}
                    </Badge>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Questions et réponses */}
          {interview.questions_reponses && interview.questions_reponses.length > 0 && (
            <Card className="mb-6">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <MessageSquare className="h-5 w-5" />
                  Questions & Réponses
                </CardTitle>
                <CardDescription>
                  Détail de vos réponses et évaluations
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  {interview.questions_reponses.map((qa, idx) => (
                    <div key={idx} className="border rounded-lg p-4">
                      <div className="flex items-start justify-between mb-3">
                        <h4 className="font-semibold text-lg flex-1">
                          Question {idx + 1}: {qa.question}
                        </h4>
                        <div className="ml-4">
                          <Badge className={qa.score >= 70 ? "bg-green-500" : qa.score >= 50 ? "bg-yellow-500" : "bg-red-500"}>
                            {qa.score.toFixed(0)}%
                          </Badge>
                        </div>
                      </div>

                      <div className="mb-3">
                        <p className="text-sm font-medium text-muted-foreground mb-1">Votre réponse:</p>
                        <p className="text-sm bg-blue-50 dark:bg-blue-950 p-3 rounded border border-blue-200 dark:border-blue-800">
                          {qa.reponse || "Aucune réponse fournie"}
                        </p>
                      </div>

                      <div className="mb-3">
                        <p className="text-sm font-medium text-muted-foreground mb-1">Feedback:</p>
                        <p className="text-sm bg-muted p-3 rounded">{qa.feedback}</p>
                      </div>

                      {qa.key_points_covered && qa.key_points_covered.length > 0 && (
                        <div className="mb-2">
                          <p className="text-sm font-medium text-green-600 mb-1">✓ Points clés couverts:</p>
                          <ul className="text-sm space-y-1 ml-4">
                            {qa.key_points_covered.map((point, pidx) => (
                              <li key={pidx} className="text-green-700">• {point}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {qa.improvements && qa.improvements.length > 0 && (
                        <div>
                          <p className="text-sm font-medium text-orange-600 mb-1">→ Améliorations suggérées:</p>
                          <ul className="text-sm space-y-1 ml-4">
                            {qa.improvements.map((imp, iidx) => (
                              <li key={iidx} className="text-orange-700">• {imp}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Recommandations */}
          {interview.recommandations && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <TrendingUp className="h-5 w-5" />
                  Recommandations
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="prose prose-sm max-w-none">
                  <p className="whitespace-pre-wrap">{interview.recommandations}</p>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}

export default InterviewDetailPage

