"use client"

import { useState, useEffect } from "react"
import { useRouter, useParams } from "next/navigation"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { 
  Loader2, 
  ArrowLeft,
  FileText,
  Building2,
  Calendar,
  TrendingUp,
  CheckCircle2,
  XCircle,
  AlertCircle,
  Award
} from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

interface MatchingDetail {
  id: number
  user_id: number
  cv_id: number | null
  job_offer_id: number | null
  cv_name: string | null
  job_title: string | null
  company_name: string | null
  score_global: number
  probabilite_acceptation: number | null
  score_competences: number | null
  score_experience: number | null
  score_localisation: number | null
  score_formation: number | null
  score_langues: number | null
  competences_matchees: string[] | null
  competences_manquantes: string[] | null
  competences_bonus: string[] | null
  recommandations: string[] | null
  matching_type: string | null
  created_at: string
}

function MatchingDetailPage() {
  const router = useRouter()
  const params = useParams()
  const matchingId = params.id as string

  const [loading, setLoading] = useState(true)
  const [matching, setMatching] = useState<MatchingDetail | null>(null)

  useEffect(() => {
    loadMatchingDetail()
  }, [matchingId])

  const loadMatchingDetail = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        router.push("/auth")
        return
      }

      const response = await fetch(API_ENDPOINTS.HISTORY.MATCHING_DETAIL(parseInt(matchingId)), {
        headers: { Authorization: `Bearer ${token}` },
      })

      if (response.ok) {
        const data = await response.json()
        setMatching(data)
      } else {
        toast.error("❌ Matching introuvable")
        router.push("/dashboard/history")
      }
    } catch (error) {
      console.error("Error loading matching:", error)
      toast.error("❌ Erreur lors du chargement")
    } finally {
      setLoading(false)
    }
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString("fr-FR", {
      day: "numeric",
      month: "long",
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
                <p className="text-gray-600">Chargement des détails...</p>
              </div>
            </Card>
          </div>
        </DashboardLayout>
      </ProtectedRoute>
    )
  }

  if (!matching) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="max-w-7xl mx-auto">
            <Card className="p-12">
              <div className="flex flex-col items-center justify-center text-center">
                <XCircle className="h-16 w-16 text-red-400 mb-4" />
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Matching introuvable</h3>
                <Button onClick={() => router.push("/dashboard/history")}>
                  <ArrowLeft className="mr-2 h-4 w-4" />
                  Retour à l'historique
                </Button>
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
          <div className="flex items-center gap-4">
            <Button variant="ghost" onClick={() => router.push("/dashboard/history")}>
              <ArrowLeft className="mr-2 h-4 w-4" />
              Retour
            </Button>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Détails du Matching</h1>
              <p className="text-gray-600 mt-1">
                Analyse de compatibilité détaillée
              </p>
            </div>
          </div>

          {/* Informations principales */}
          <Card>
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <CardTitle className="text-2xl mb-2">{matching.job_title}</CardTitle>
                  <div className="flex items-center gap-4 text-gray-600">
                    <div className="flex items-center gap-1">
                      <Building2 className="h-4 w-4" />
                      {matching.company_name}
                    </div>
                    <div className="flex items-center gap-1">
                      <FileText className="h-4 w-4" />
                      {matching.cv_name}
                    </div>
                    <div className="flex items-center gap-1">
                      <Calendar className="h-4 w-4" />
                      {formatDate(matching.created_at)}
                    </div>
                  </div>
                </div>
                <Badge className={`${getScoreBadgeColor(matching.score_global)} border text-xl px-6 py-2`}>
                  {matching.score_global}% match
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium text-gray-700">Score global</span>
                    <span className={`text-lg font-bold ${getScoreColor(matching.score_global)}`}>
                      {matching.score_global}%
                    </span>
                  </div>
                  <Progress value={matching.score_global} className="h-3" />
                </div>

                {matching.probabilite_acceptation && (
                  <div className="flex items-center justify-between p-4 bg-blue-50 rounded-lg">
                    <span className="text-sm font-medium text-blue-900">Probabilité d'acceptation</span>
                    <span className="text-xl font-bold text-blue-700">
                      {matching.probabilite_acceptation}%
                    </span>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Scores détaillés */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Award className="h-5 w-5 text-purple-600" />
                Scores par Critère
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {matching.score_competences !== null && (
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Compétences</span>
                      <span className={`font-semibold ${getScoreColor(matching.score_competences)}`}>
                        {matching.score_competences}%
                      </span>
                    </div>
                    <Progress value={matching.score_competences} className="h-2" />
                  </div>
                )}

                {matching.score_experience !== null && (
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Expérience</span>
                      <span className={`font-semibold ${getScoreColor(matching.score_experience)}`}>
                        {matching.score_experience}%
                      </span>
                    </div>
                    <Progress value={matching.score_experience} className="h-2" />
                  </div>
                )}

                {matching.score_localisation !== null && (
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Localisation</span>
                      <span className={`font-semibold ${getScoreColor(matching.score_localisation)}`}>
                        {matching.score_localisation}%
                      </span>
                    </div>
                    <Progress value={matching.score_localisation} className="h-2" />
                  </div>
                )}

                {matching.score_formation !== null && (
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Formation</span>
                      <span className={`font-semibold ${getScoreColor(matching.score_formation)}`}>
                        {matching.score_formation}%
                      </span>
                    </div>
                    <Progress value={matching.score_formation} className="h-2" />
                  </div>
                )}

                {matching.score_langues !== null && (
                  <div>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-700">Langues</span>
                      <span className={`font-semibold ${getScoreColor(matching.score_langues)}`}>
                        {matching.score_langues}%
                      </span>
                    </div>
                    <Progress value={matching.score_langues} className="h-2" />
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Compétences */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Compétences matchées */}
            {matching.competences_matchees && matching.competences_matchees.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-green-700">
                    <CheckCircle2 className="h-5 w-5" />
                    Compétences Matchées
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex flex-wrap gap-2">
                    {matching.competences_matchees.map((skill, index) => (
                      <Badge key={index} className="bg-green-50 text-green-700 border-green-200">
                        {skill}
                      </Badge>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Compétences manquantes */}
            {matching.competences_manquantes && matching.competences_manquantes.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-orange-700">
                    <AlertCircle className="h-5 w-5" />
                    Compétences Manquantes
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex flex-wrap gap-2">
                    {matching.competences_manquantes.map((skill, index) => (
                      <Badge key={index} className="bg-orange-50 text-orange-700 border-orange-200">
                        {skill}
                      </Badge>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )}

            {/* Compétences bonus */}
            {matching.competences_bonus && matching.competences_bonus.length > 0 && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-blue-700">
                    <TrendingUp className="h-5 w-5" />
                    Compétences Bonus
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex flex-wrap gap-2">
                    {matching.competences_bonus.slice(0, 10).map((skill, index) => (
                      <Badge key={index} className="bg-blue-50 text-blue-700 border-blue-200">
                        {skill}
                      </Badge>
                    ))}
                    {matching.competences_bonus.length > 10 && (
                      <Badge className="bg-gray-50 text-gray-700 border-gray-200">
                        +{matching.competences_bonus.length - 10}
                      </Badge>
                    )}
                  </div>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Recommandations */}
          {matching.recommandations && matching.recommandations.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Recommandations</CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {matching.recommandations.map((rec, index) => (
                    <li key={index} className="flex items-start gap-2">
                      <span className="text-blue-600 mt-1">•</span>
                      <span className="text-gray-700">{rec}</span>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          )}
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}

export default MatchingDetailPage

