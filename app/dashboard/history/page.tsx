"use client"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { 
  Loader2, 
  MessageSquare, 
  TrendingUp, 
  Calendar,
  Trophy,
  Target,
  Trash2,
  Eye,
  BarChart3,
  CheckCircle2,
  XCircle,
  AlertCircle
} from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

interface InterviewHistoryItem {
  id: number
  job_title: string | null
  company_name: string | null
  score_global: number
  total_questions: number
  questions_answered: number
  created_at: string
}

interface MatchingHistoryItem {
  id: number
  cv_name: string | null
  job_title: string | null
  company_name: string | null
  score_global: number
  probabilite_acceptation: number | null
  created_at: string
}

interface Statistics {
  total_interviews: number
  average_interview_score: number
  total_matchings: number
  average_matching_score: number
  best_interview_score: number | null
  best_matching_score: number | null
  recent_activity_count: number
}

function HistoryPage() {
  const router = useRouter()
  const [loading, setLoading] = useState(true)
  const [interviews, setInterviews] = useState<InterviewHistoryItem[]>([])
  const [matchings, setMatchings] = useState<MatchingHistoryItem[]>([])
  const [statistics, setStatistics] = useState<Statistics | null>(null)
  const [activeTab, setActiveTab] = useState("interviews")

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        router.push("/auth")
        return
      }

      const headers = { Authorization: `Bearer ${token}` }

      // Charger les statistiques
      const statsResponse = await fetch(API_ENDPOINTS.HISTORY.STATISTICS, { headers })
      if (statsResponse.ok) {
        const statsData = await statsResponse.json()
        setStatistics(statsData)
      }

      // Charger les entretiens
      const interviewsResponse = await fetch(API_ENDPOINTS.HISTORY.INTERVIEWS, { headers })
      if (interviewsResponse.ok) {
        const interviewsData = await interviewsResponse.json()
        setInterviews(interviewsData)
      }

      // Charger les matchings
      const matchingsResponse = await fetch(API_ENDPOINTS.HISTORY.MATCHINGS, { headers })
      if (matchingsResponse.ok) {
        const matchingsData = await matchingsResponse.json()
        setMatchings(matchingsData)
      }

    } catch (error) {
      console.error("Error loading history:", error)
      toast.error("❌ Erreur lors du chargement de l'historique")
    } finally {
      setLoading(false)
    }
  }

  const handleDeleteInterview = async (id: number) => {
    try {
      const token = localStorage.getItem("token")
      const response = await fetch(API_ENDPOINTS.HISTORY.DELETE_INTERVIEW(id), {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` },
      })

      if (response.ok) {
        setInterviews(interviews.filter((item) => item.id !== id))
        toast.success("✅ Entretien supprimé")
      } else {
        toast.error("❌ Erreur lors de la suppression")
      }
    } catch (error) {
      console.error("Error deleting interview:", error)
      toast.error("❌ Erreur lors de la suppression")
    }
  }

  const handleDeleteMatching = async (id: number) => {
    try {
      const token = localStorage.getItem("token")
      const response = await fetch(API_ENDPOINTS.HISTORY.DELETE_MATCHING(id), {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` },
      })

      if (response.ok) {
        setMatchings(matchings.filter((item) => item.id !== id))
        toast.success("✅ Matching supprimé")
      } else {
        toast.error("❌ Erreur lors de la suppression")
      }
    } catch (error) {
      console.error("Error deleting matching:", error)
      toast.error("❌ Erreur lors de la suppression")
    }
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString("fr-FR", {
      day: "numeric",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    })
  }

  const getScoreColor = (score: number) => {
    if (score >= 80) return "text-green-600"
    if (score >= 60) return "text-orange-600"
    return "text-red-600"
  }

  const getScoreBadgeColor = (score: number) => {
    if (score >= 80) return "bg-green-100 text-green-700 border-green-300"
    if (score >= 60) return "bg-orange-100 text-orange-700 border-orange-300"
    return "bg-red-100 text-red-700 border-red-300"
  }

  if (loading) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="max-w-7xl mx-auto">
            <Card className="p-12">
              <div className="flex flex-col items-center justify-center">
                <Loader2 className="h-12 w-12 text-blue-600 animate-spin mb-4" />
                <p className="text-gray-600">Chargement de l'historique...</p>
              </div>
            </Card>
          </div>
        </DashboardLayout>
      </ProtectedRoute>
    )
  }

  return (
    <ProtectedRoute>
      <DashboardLayout>
        <div className="max-w-7xl mx-auto space-y-6">
          {/* Header */}
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Historique</h1>
            <p className="text-gray-600 mt-2">
              Consultez vos entretiens et matchings passés
            </p>
          </div>

          {/* Statistiques */}
          {statistics && (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <Card>
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-600">Entretiens</p>
                      <p className="text-2xl font-bold text-gray-900">{statistics.total_interviews}</p>
                    </div>
                    <MessageSquare className="h-8 w-8 text-purple-600" />
                  </div>
                  {statistics.average_interview_score > 0 && (
                    <p className="text-sm text-gray-500 mt-2">
                      Moyenne: {statistics.average_interview_score}%
                    </p>
                  )}
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-600">Matchings</p>
                      <p className="text-2xl font-bold text-gray-900">{statistics.total_matchings}</p>
                    </div>
                    <TrendingUp className="h-8 w-8 text-blue-600" />
                  </div>
                  {statistics.average_matching_score > 0 && (
                    <p className="text-sm text-gray-500 mt-2">
                      Moyenne: {statistics.average_matching_score}%
                    </p>
                  )}
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-600">Meilleur score</p>
                      <p className="text-2xl font-bold text-green-600">
                        {statistics.best_interview_score || 0}%
                      </p>
                    </div>
                    <Trophy className="h-8 w-8 text-yellow-600" />
                  </div>
                  <p className="text-sm text-gray-500 mt-2">Entretien</p>
                </CardContent>
              </Card>

              <Card>
                <CardContent className="p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-600">Activité récente</p>
                      <p className="text-2xl font-bold text-gray-900">
                        {statistics.recent_activity_count}
                      </p>
                    </div>
                    <BarChart3 className="h-8 w-8 text-indigo-600" />
                  </div>
                  <p className="text-sm text-gray-500 mt-2">7 derniers jours</p>
                </CardContent>
              </Card>
            </div>
          )}

          {/* Tabs */}
          <Card>
            <CardContent className="p-6">
              <Tabs value={activeTab} onValueChange={setActiveTab}>
                <TabsList className="grid w-full grid-cols-2">
                  <TabsTrigger value="interviews">
                    <MessageSquare className="mr-2 h-4 w-4" />
                    Entretiens ({interviews.length})
                  </TabsTrigger>
                  <TabsTrigger value="matchings">
                    <TrendingUp className="mr-2 h-4 w-4" />
                    Matchings ({matchings.length})
                  </TabsTrigger>
                </TabsList>

                {/* Tab Entretiens */}
                <TabsContent value="interviews" className="space-y-4 mt-6">
                  {interviews.length === 0 ? (
                    <div className="text-center py-12">
                      <MessageSquare className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                      <h3 className="text-lg font-semibold text-gray-900 mb-2">
                        Aucun entretien
                      </h3>
                      <p className="text-gray-500 mb-4">
                        Commencez un entretien de simulation pour voir votre historique
                      </p>
                      <Button onClick={() => router.push("/dashboard")}>
                        Trouver une offre
                      </Button>
                    </div>
                  ) : (
                    interviews.map((interview) => (
                      <Card key={interview.id} className="hover:shadow-md transition-shadow">
                        <CardContent className="p-6">
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <div className="flex items-center gap-3 mb-2">
                                <h3 className="font-semibold text-lg text-gray-900">
                                  {interview.job_title || "Entretien"}
                                </h3>
                                <Badge className={`${getScoreBadgeColor(interview.score_global)} border`}>
                                  {interview.score_global}%
                                </Badge>
                              </div>
                              
                              {interview.company_name && (
                                <p className="text-gray-600 mb-2">{interview.company_name}</p>
                              )}
                              
                              <div className="flex items-center gap-4 text-sm text-gray-500">
                                <div className="flex items-center gap-1">
                                  <Calendar className="h-4 w-4" />
                                  {formatDate(interview.created_at)}
                                </div>
                                <div className="flex items-center gap-1">
                                  <Target className="h-4 w-4" />
                                  {interview.questions_answered}/{interview.total_questions} questions
                                </div>
                              </div>
                              
                              <div className="mt-3">
                                <Progress value={interview.score_global} className="h-2" />
                              </div>
                            </div>

                            <div className="flex gap-2 ml-4">
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => router.push(`/dashboard/history/interview/${interview.id}`)}
                              >
                                <Eye className="h-4 w-4" />
                              </Button>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleDeleteInterview(interview.id)}
                              >
                                <Trash2 className="h-4 w-4 text-red-500" />
                              </Button>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))
                  )}
                </TabsContent>

                {/* Tab Matchings */}
                <TabsContent value="matchings" className="space-y-4 mt-6">
                  {matchings.length === 0 ? (
                    <div className="text-center py-12">
                      <TrendingUp className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                      <h3 className="text-lg font-semibold text-gray-900 mb-2">
                        Aucun matching
                      </h3>
                      <p className="text-gray-500 mb-4">
                        Analysez une offre pour voir votre historique de matching
                      </p>
                      <Button onClick={() => router.push("/dashboard")}>
                        Trouver une offre
                      </Button>
                    </div>
                  ) : (
                    matchings.map((matching) => (
                      <Card key={matching.id} className="hover:shadow-md transition-shadow">
                        <CardContent className="p-6">
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <div className="flex items-center gap-3 mb-2">
                                <h3 className="font-semibold text-lg text-gray-900">
                                  {matching.job_title || "Matching"}
                                </h3>
                                <Badge className={`${getScoreBadgeColor(matching.score_global)} border`}>
                                  {matching.score_global}% match
                                </Badge>
                              </div>
                              
                              <div className="flex items-center gap-2 text-sm text-gray-600 mb-2">
                                <span>{matching.cv_name}</span>
                                {matching.company_name && (
                                  <>
                                    <span>•</span>
                                    <span>{matching.company_name}</span>
                                  </>
                                )}
                              </div>
                              
                              <div className="flex items-center gap-4 text-sm text-gray-500">
                                <div className="flex items-center gap-1">
                                  <Calendar className="h-4 w-4" />
                                  {formatDate(matching.created_at)}
                                </div>
                                {matching.probabilite_acceptation && (
                                  <div className="flex items-center gap-1">
                                    <CheckCircle2 className="h-4 w-4" />
                                    {matching.probabilite_acceptation}% acceptation
                                  </div>
                                )}
                              </div>
                              
                              <div className="mt-3">
                                <Progress value={matching.score_global} className="h-2" />
                              </div>
                            </div>

                            <div className="flex gap-2 ml-4">
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => router.push(`/dashboard/history/matching/${matching.id}`)}
                              >
                                <Eye className="h-4 w-4" />
                              </Button>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleDeleteMatching(matching.id)}
                              >
                                <Trash2 className="h-4 w-4 text-red-500" />
                              </Button>
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))
                  )}
                </TabsContent>
              </Tabs>
            </CardContent>
          </Card>
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}

export default HistoryPage

