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
  Loader2, 
  FileText, 
  TrendingUp, 
  Building2, 
  MapPin, 
  Briefcase,
  ArrowLeft,
  CheckCircle2,
  XCircle,
  AlertCircle
} from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

interface MatchedCV {
  cv_id: number
  cv_name: string
  match_score: number
  matched_skills: string[]
  missing_skills: string[]
  extra_skills: string[]
}

interface JobOffer {
  id: number
  titre: string
  entreprise: string
  ville: string
  type: string
  salaire: string
  competences: string[]
  description?: string
}

function MatchingPage() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const jobOfferId = searchParams.get("job_offer_id")
  const specificCVId = searchParams.get("cv_id") // CV spécifique sélectionné

  const [loading, setLoading] = useState(true)
  const [jobOffer, setJobOffer] = useState<JobOffer | null>(null)
  const [matches, setMatches] = useState<MatchedCV[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!jobOfferId) {
      toast.error("❌ ID d'offre manquant")
      router.push("/dashboard")
      return
    }
    
    loadMatchingData()
  }, [jobOfferId])

  const loadMatchingData = async () => {
    setLoading(true)
    setError(null)
    
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        router.push("/auth")
        return
      }

      // Charger les détails de l'offre
      const offerResponse = await fetch(`${API_ENDPOINTS.JOBS.BASE}/${jobOfferId}`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (!offerResponse.ok) {
        throw new Error("Erreur lors du chargement de l'offre")
      }

      const offerData = await offerResponse.json()
      setJobOffer(offerData)

      // Charger le matching
      const matchUrl = specificCVId 
        ? `${API_ENDPOINTS.MATCHING.MATCH_CV_TO_OFFER}?job_offer_id=${jobOfferId}&cv_id=${specificCVId}`
        : `${API_ENDPOINTS.MATCHING.MATCH_CV_TO_OFFER}?job_offer_id=${jobOfferId}`
      
      const matchResponse = await fetch(matchUrl, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (!matchResponse.ok) {
        throw new Error("Erreur lors du matching")
      }

      const matchData = await matchResponse.json()
      
      // Trier par score décroissant
      const sortedMatches = matchData.matches.sort((a: MatchedCV, b: MatchedCV) => 
        b.match_score - a.match_score
      )
      
      setMatches(sortedMatches)

      if (sortedMatches.length === 0) {
        toast.info("ℹ️ Aucun CV trouvé", {
          description: "Uploadez un CV pour voir les correspondances"
        })
      } else {
        toast.success(`✅ ${sortedMatches.length} CV analysé${sortedMatches.length > 1 ? 's' : ''}`)
      }
    } catch (error) {
      console.error("Error loading matching data:", error)
      setError("Impossible de charger les données de matching")
      toast.error("❌ Erreur lors du chargement")
    } finally {
      setLoading(false)
    }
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

  const getScoreLabel = (score: number) => {
    if (score >= 80) return "Excellent match"
    if (score >= 60) return "Bon match"
    if (score >= 40) return "Match moyen"
    return "Match faible"
  }

  if (loading) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="max-w-7xl mx-auto">
            <Card className="p-12">
              <div className="flex flex-col items-center justify-center">
                <Loader2 className="h-12 w-12 text-blue-600 animate-spin mb-4" />
                <p className="text-gray-600">Analyse en cours...</p>
                <p className="text-sm text-gray-500 mt-2">Comparaison de vos CVs avec l'offre</p>
              </div>
            </Card>
          </div>
        </DashboardLayout>
      </ProtectedRoute>
    )
  }

  if (error || !jobOffer) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="max-w-7xl mx-auto">
            <Card className="p-12">
              <div className="flex flex-col items-center justify-center text-center">
                <XCircle className="h-16 w-16 text-red-400 mb-4" />
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Erreur de chargement</h3>
                <p className="text-gray-500 mb-4">{error || "Offre introuvable"}</p>
                <Button onClick={() => router.push("/dashboard")}>
                  <ArrowLeft className="mr-2 h-4 w-4" />
                  Retour au dashboard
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
          {/* Header avec bouton retour */}
          <div className="flex items-center gap-4">
            <Button variant="ghost" onClick={() => router.back()}>
              <ArrowLeft className="mr-2 h-4 w-4" />
              Retour
            </Button>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Analyse de Compatibilité</h1>
              <p className="text-gray-600 mt-1">
                Découvrez quel CV correspond le mieux à cette offre
              </p>
            </div>
          </div>

          {/* Détails de l'offre */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Briefcase className="h-5 w-5 text-blue-600" />
                Offre d'emploi
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">{jobOffer.titre}</h2>
                  <div className="flex items-center gap-4 mt-2 text-gray-600">
                    <div className="flex items-center gap-1">
                      <Building2 className="h-4 w-4" />
                      {jobOffer.entreprise}
                    </div>
                    <div className="flex items-center gap-1">
                      <MapPin className="h-4 w-4" />
                      {jobOffer.ville}
                    </div>
                    <Badge variant="outline">{jobOffer.type}</Badge>
                  </div>
                </div>

                {jobOffer.salaire && (
                  <div>
                    <span className="font-semibold text-gray-900">{jobOffer.salaire}</span>
                  </div>
                )}

                {jobOffer.competences && jobOffer.competences.length > 0 && (
                  <div>
                    <p className="text-sm font-medium text-gray-700 mb-2">
                      Compétences requises ({jobOffer.competences.length})
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {jobOffer.competences.map((skill, index) => (
                        <Badge key={index} variant="outline" className="bg-blue-50 text-blue-700 border-blue-200">
                          {skill}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Résultats du matching */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5 text-purple-600" />
                Résultats du Matching
              </CardTitle>
              <CardDescription>
                {matches.length > 0 
                  ? `${matches.length} CV analysé${matches.length > 1 ? 's' : ''} • Classés par score de compatibilité`
                  : "Aucun CV trouvé"}
              </CardDescription>
            </CardHeader>
            <CardContent>
              {matches.length === 0 ? (
                <div className="text-center py-12">
                  <FileText className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Aucun CV à analyser</h3>
                  <p className="text-gray-500 mb-4">
                    Uploadez un CV pour voir les correspondances avec cette offre
                  </p>
                  <Button onClick={() => router.push("/dashboard")}>
                    Uploader un CV
                  </Button>
                </div>
              ) : (
                <div className="space-y-4">
                  {matches.map((match) => (
                    <Card key={match.cv_id} className="hover:shadow-md transition-shadow">
                      <CardContent className="p-6">
                        <div className="flex items-start justify-between mb-4">
                          <div className="flex items-center gap-4">
                            <div className="p-3 bg-purple-100 rounded-lg">
                              <FileText className="h-6 w-6 text-purple-600" />
                            </div>
                            <div>
                              <h3 className="font-semibold text-gray-900">{match.cv_name}</h3>
                              <p className="text-sm text-gray-500">{getScoreLabel(match.match_score)}</p>
                            </div>
                          </div>
                          <Badge className={`${getScoreBadgeColor(match.match_score)} border text-lg px-4 py-1`}>
                            {match.match_score}%
                          </Badge>
                        </div>

                        {/* Barre de progression */}
                        <div className="mb-6">
                          <Progress value={match.match_score} className="h-2" />
                        </div>

                        {/* Détails des compétences */}
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                          {/* Compétences correspondantes */}
                          {match.matched_skills.length > 0 && (
                            <div>
                              <div className="flex items-center gap-2 mb-2">
                                <CheckCircle2 className="h-4 w-4 text-green-600" />
                                <span className="text-sm font-medium text-gray-700">
                                  Compétences matchées ({match.matched_skills.length})
                                </span>
                              </div>
                              <div className="flex flex-wrap gap-1">
                                {match.matched_skills.map((skill, index) => (
                                  <Badge 
                                    key={index} 
                                    variant="outline" 
                                    className="bg-green-50 text-green-700 border-green-200 text-xs"
                                  >
                                    {skill}
                                  </Badge>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Compétences manquantes */}
                          {match.missing_skills.length > 0 && (
                            <div>
                              <div className="flex items-center gap-2 mb-2">
                                <AlertCircle className="h-4 w-4 text-orange-600" />
                                <span className="text-sm font-medium text-gray-700">
                                  Compétences manquantes ({match.missing_skills.length})
                                </span>
                              </div>
                              <div className="flex flex-wrap gap-1">
                                {match.missing_skills.map((skill, index) => (
                                  <Badge 
                                    key={index} 
                                    variant="outline" 
                                    className="bg-orange-50 text-orange-700 border-orange-200 text-xs"
                                  >
                                    {skill}
                                  </Badge>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Compétences supplémentaires */}
                          {match.extra_skills.length > 0 && (
                            <div>
                              <div className="flex items-center gap-2 mb-2">
                                <TrendingUp className="h-4 w-4 text-blue-600" />
                                <span className="text-sm font-medium text-gray-700">
                                  Compétences bonus ({match.extra_skills.length})
                                </span>
                              </div>
                              <div className="flex flex-wrap gap-1">
                                {match.extra_skills.slice(0, 5).map((skill, index) => (
                                  <Badge 
                                    key={index} 
                                    variant="outline" 
                                    className="bg-blue-50 text-blue-700 border-blue-200 text-xs"
                                  >
                                    {skill}
                                  </Badge>
                                ))}
                                {match.extra_skills.length > 5 && (
                                  <Badge 
                                    variant="outline" 
                                    className="bg-gray-50 text-gray-700 border-gray-200 text-xs"
                                  >
                                    +{match.extra_skills.length - 5}
                                  </Badge>
                                )}
                              </div>
                            </div>
                          )}
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}

export default MatchingPage

