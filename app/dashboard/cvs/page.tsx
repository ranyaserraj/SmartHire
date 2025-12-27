"use client"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { FileText, Upload, Trash2, MessageSquare, Loader2 } from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

interface CV {
  id: number
  nom_fichier: string
  date_upload: string
  chemin_fichier: string
  competences_extraites: string[] | null
  created_at: string
}

function CVsPage() {
  const router = useRouter()
  const [cvs, setCvs] = useState<CV[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchCVs()
  }, [])

  const fetchCVs = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        router.push("/auth")
        return
      }

      const response = await fetch(API_ENDPOINTS.CVS.LIST, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        throw new Error("Erreur lors de la récupération des CVs")
      }

      const data = await response.json()
      setCvs(data || [])
    } catch (error) {
      console.error("Error fetching CVs:", error)
      toast.error("❌ Erreur lors du chargement des CVs")
    } finally {
      setLoading(false)
    }
  }

  const handleUpload = () => {
    router.push("/dashboard")
  }

  const handleDelete = async (id: number) => {
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        return
      }

      const response = await fetch(API_ENDPOINTS.CVS.DELETE(id), {
        method: "DELETE",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })

      if (!response.ok) {
        throw new Error("Erreur lors de la suppression")
      }

      setCvs(cvs.filter((cv) => cv.id !== id))
      toast.success("✅ CV supprimé avec succès")
    } catch (error) {
      console.error("Error deleting CV:", error)
      toast.error("❌ Erreur lors de la suppression du CV")
    }
  }

  const handleInterviewPrep = (cvId: number, hasSkills: boolean) => {
    if (!hasSkills) {
      toast.error("❌ Ce CV n'a pas de compétences extraites. Veuillez d'abord extraire les compétences.")
      return
    }
    router.push(`/dashboard/interview-prep?cv_id=${cvId}`)
  }

  const formatDate = (dateString: string) => {
    try {
      const date = new Date(dateString)
      return date.toLocaleDateString("fr-FR", {
        day: "numeric",
        month: "short",
        year: "numeric",
      })
    } catch {
      return dateString
    }
  }

  return (
    <ProtectedRoute>
      <DashboardLayout>
        <div className="max-w-7xl mx-auto">
          <div className="flex items-center justify-between mb-8">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Mes CV</h1>
              <p className="text-gray-600 mt-2">Gérez tous vos CV en un seul endroit</p>
            </div>
            <Button onClick={handleUpload}>
              <Upload className="mr-2 h-4 w-4" />
              Upload nouveau CV
            </Button>
          </div>

          {loading ? (
            <Card className="p-12">
              <div className="flex flex-col items-center justify-center">
                <Loader2 className="h-12 w-12 text-blue-600 animate-spin mb-4" />
                <p className="text-gray-600">Chargement de vos CVs...</p>
              </div>
            </Card>
          ) : cvs.length === 0 ? (
            <Card className="p-12">
              <div className="flex flex-col items-center justify-center text-center">
                <FileText className="h-16 w-16 text-gray-400 mb-4" />
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Aucun CV uploadé</h3>
                <p className="text-gray-500 mb-4 max-w-md">
                  Commencez par uploader votre CV pour recevoir des recommandations d'offres personnalisées
                </p>
                <Button onClick={handleUpload}>
                  <Upload className="mr-2 h-4 w-4" />
                  Uploader mon premier CV
                </Button>
              </div>
            </Card>
          ) : (
            <div className="grid grid-cols-1 gap-6">
              {cvs.map((cv) => {
                const hasSkills = cv.competences_extraites && cv.competences_extraites.length > 0
                const skills = cv.competences_extraites || []
                
                return (
                  <Card key={cv.id}>
                    <CardContent className="p-6">
                      <div className="flex flex-col gap-4">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-4">
                            <div className="p-3 bg-blue-100 rounded-lg">
                              <FileText className="h-6 w-6 text-blue-600" />
                            </div>
                            <div>
                              <h3 className="font-semibold text-gray-900">{cv.nom_fichier}</h3>
                              <p className="text-sm text-gray-500">
                                Uploadé le {formatDate(cv.date_upload || cv.created_at)}
                              </p>
                            </div>
                          </div>

                          <div className="flex gap-2">
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() => {
                                // Gérer les chemins relatifs et absolus
                                let url = cv.chemin_fichier
                                if (url.startsWith('/uploads/')) {
                                  // Chemin relatif - préfixer avec l'URL du backend
                                  url = `http://localhost:8000${url}`
                                } else if (url.includes('uploads/cvs/')) {
                                  // Chemin absolu - extraire juste le nom du fichier
                                  const filename = url.split('/').pop() || url.split('\\').pop()
                                  url = `http://localhost:8000/uploads/cvs/${filename}`
                                } else {
                                  // Format inconnu - essayer quand même
                                  url = `http://localhost:8000/uploads/cvs/${url}`
                                }
                                window.open(url, '_blank')
                              }}
                            >
                              <FileText className="mr-2 h-4 w-4" />
                              Voir CV
                            </Button>
                            {hasSkills && (
                              <Button
                                variant="default"
                                size="sm"
                                onClick={() => handleInterviewPrep(cv.id, hasSkills)}
                                className="bg-purple-600 hover:bg-purple-700"
                              >
                                <MessageSquare className="mr-2 h-4 w-4" />
                                Préparer l'entretien
                              </Button>
                            )}
                            <Button variant="ghost" size="sm" onClick={() => handleDelete(cv.id)}>
                              <Trash2 className="h-4 w-4 text-red-500" />
                            </Button>
                          </div>
                        </div>

                        {/* Compétences extraites */}
                        {hasSkills ? (
                          <div className="mt-2 pt-4 border-t border-gray-200">
                            <p className="text-sm font-medium text-gray-700 mb-2">
                              Compétences extraites ({skills.length})
                            </p>
                            <div className="flex flex-wrap gap-2">
                              {skills.slice(0, 10).map((skill, index) => (
                                <Badge key={index} variant="outline" className="text-xs">
                                  {skill}
                                </Badge>
                              ))}
                              {skills.length > 10 && (
                                <Badge variant="outline" className="text-xs">
                                  +{skills.length - 10} autres
                                </Badge>
                              )}
                            </div>
                          </div>
                        ) : (
                          <div className="mt-2 pt-4 border-t border-gray-200">
                            <p className="text-sm text-gray-500 italic">
                              ⚠️ Aucune compétence extraite. Les compétences seront extraites automatiquement après l'upload.
                            </p>
                          </div>
                        )}
                      </div>
                    </CardContent>
                  </Card>
                )
              })}
            </div>
          )}
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}

export default CVsPage


