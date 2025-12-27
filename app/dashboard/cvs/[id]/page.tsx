"use client"

import { useState, useEffect } from "react"
import { useRouter, useParams } from "next/navigation"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { 
  Loader2, 
  ArrowLeft,
  FileText,
  Calendar,
  Mail,
  Phone,
  MapPin,
  Download,
  XCircle
} from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

interface CVDetail {
  id: number
  nom_fichier: string
  type_fichier: string
  chemin_fichier: string
  contenu_texte: string
  nom_complet: string | null
  email_cv: string | null
  telephone_cv: string | null
  ville: string | null
  competences_extraites: string[] | null
  date_upload: string
  created_at: string
}

function CVDetailPage() {
  const router = useRouter()
  const params = useParams()
  const cvId = params.id as string

  const [loading, setLoading] = useState(true)
  const [cv, setCV] = useState<CVDetail | null>(null)

  useEffect(() => {
    loadCVDetail()
  }, [cvId])

  const loadCVDetail = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté")
        router.push("/auth")
        return
      }

      const response = await fetch(API_ENDPOINTS.CVS.GET(parseInt(cvId)), {
        headers: { Authorization: `Bearer ${token}` },
      })

      if (response.ok) {
        const data = await response.json()
        setCV(data)
      } else {
        toast.error("❌ CV introuvable")
        router.push("/dashboard/cvs")
      }
    } catch (error) {
      console.error("Error loading CV:", error)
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

  if (!cv) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="max-w-7xl mx-auto">
            <Card className="p-12">
              <div className="flex flex-col items-center justify-center text-center">
                <XCircle className="h-16 w-16 text-red-400 mb-4" />
                <h3 className="text-lg font-semibold text-gray-900 mb-2">CV introuvable</h3>
                <Button onClick={() => router.push("/dashboard/cvs")}>
                  <ArrowLeft className="mr-2 h-4 w-4" />
                  Retour aux CVs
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
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <Button variant="ghost" onClick={() => router.push("/dashboard/cvs")}>
                <ArrowLeft className="mr-2 h-4 w-4" />
                Retour
              </Button>
              <div>
                <h1 className="text-3xl font-bold text-gray-900">Détails du CV</h1>
                <p className="text-gray-600 mt-1">
                  Informations complètes du curriculum vitae
                </p>
              </div>
            </div>
            <Button variant="outline">
              <Download className="mr-2 h-4 w-4" />
              Télécharger
            </Button>
          </div>

          {/* Informations du fichier */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <FileText className="h-5 w-5 text-blue-600" />
                {cv.nom_fichier}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Type de fichier</p>
                  <p className="font-medium text-gray-900">{cv.type_fichier.toUpperCase()}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Date d'upload</p>
                  <p className="font-medium text-gray-900">{formatDate(cv.date_upload || cv.created_at)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Compétences extraites</p>
                  <p className="font-medium text-gray-900">
                    {cv.competences_extraites?.length || 0} compétences
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Informations personnelles */}
          {(cv.nom_complet || cv.email_cv || cv.telephone_cv || cv.ville) && (
            <Card>
              <CardHeader>
                <CardTitle>Informations Personnelles</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {cv.nom_complet && (
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-blue-100 rounded-lg">
                        <FileText className="h-5 w-5 text-blue-600" />
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Nom complet</p>
                        <p className="font-medium text-gray-900">{cv.nom_complet}</p>
                      </div>
                    </div>
                  )}
                  {cv.email_cv && (
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-green-100 rounded-lg">
                        <Mail className="h-5 w-5 text-green-600" />
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Email</p>
                        <p className="font-medium text-gray-900">{cv.email_cv}</p>
                      </div>
                    </div>
                  )}
                  {cv.telephone_cv && (
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-purple-100 rounded-lg">
                        <Phone className="h-5 w-5 text-purple-600" />
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Téléphone</p>
                        <p className="font-medium text-gray-900">{cv.telephone_cv}</p>
                      </div>
                    </div>
                  )}
                  {cv.ville && (
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-orange-100 rounded-lg">
                        <MapPin className="h-5 w-5 text-orange-600" />
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Ville</p>
                        <p className="font-medium text-gray-900">{cv.ville}</p>
                      </div>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Compétences */}
          {cv.competences_extraites && cv.competences_extraites.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Compétences Extraites ({cv.competences_extraites.length})</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex flex-wrap gap-2">
                  {cv.competences_extraites.map((skill, index) => (
                    <Badge key={index} variant="outline" className="text-sm">
                      {skill}
                    </Badge>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}

          {/* Contenu texte */}
          {cv.contenu_texte && (
            <Card>
              <CardHeader>
                <CardTitle>Contenu du CV</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="bg-gray-50 p-4 rounded-lg max-h-96 overflow-y-auto">
                  <pre className="whitespace-pre-wrap text-sm text-gray-700 font-sans">
                    {cv.contenu_texte}
                  </pre>
                </div>
              </CardContent>
            </Card>
          )}
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}

export default CVDetailPage

