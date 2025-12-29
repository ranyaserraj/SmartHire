"use client"

import { useState, useEffect } from "react"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Heart, Building2, MapPin, Clock, Briefcase, Loader2, ExternalLink, Target, TrendingUp, Trash2, FileText } from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

export default function FavoritesPage() {
  const [favorites, setFavorites] = useState<any[]>([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    loadFavorites()
  }, [])

  const loadFavorites = async () => {
    const token = localStorage.getItem("token")
    if (!token) {
      setIsLoading(false)
      return
    }

    setIsLoading(true)
    try {
      const response = await fetch(API_ENDPOINTS.FAVORITES.LIST, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (response.ok) {
        const data = await response.json()
        setFavorites(data)
      } else {
        toast.error("Erreur lors du chargement des favoris")
      }
    } catch (error) {
      console.error("Erreur:", error)
      toast.error("Erreur lors du chargement des favoris")
    } finally {
      setIsLoading(false)
    }
  }

  const removeFavorite = async (jobOfferId: number) => {
    const token = localStorage.getItem("token")
    if (!token) return

    try {
      const response = await fetch(API_ENDPOINTS.FAVORITES.DELETE(jobOfferId), {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (response.ok) {
        setFavorites(prev => prev.filter(fav => fav.job_offer_id !== jobOfferId))
        toast.success("Offre retirée des favoris")
      } else {
        toast.error("Erreur lors de la suppression")
      }
    } catch (error) {
      console.error("Erreur:", error)
      toast.error("Erreur lors de la suppression")
    }
  }

  const getScoreBadgeColor = (score: number) => {
    if (score >= 80) return "bg-green-500 text-white"
    if (score >= 60) return "bg-blue-500 text-white"
    if (score >= 40) return "bg-orange-500 text-white"
    return "bg-gray-500 text-white"
  }

  return (
    <ProtectedRoute>
      <DashboardLayout>
        <div className="p-6 max-w-7xl mx-auto">
      <div className="mb-6">
        <div className="flex items-center gap-3 mb-2">
          <Heart className="h-8 w-8 text-red-500 fill-red-500" />
          <h1 className="text-3xl font-bold">Mes Offres Favorites</h1>
        </div>
        <p className="text-gray-600">
          Retrouvez toutes les offres d'emploi que vous avez sauvegardées
        </p>
      </div>

      {isLoading ? (
        <div className="flex items-center justify-center py-12">
          <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
        </div>
      ) : favorites.length === 0 ? (
        <Card>
          <CardContent className="py-12">
            <div className="text-center text-gray-500">
              <Heart className="h-16 w-16 mx-auto mb-4 opacity-30" />
              <p className="text-lg font-semibold mb-2">Aucune offre favorite</p>
              <p className="text-sm">
                Cliquez sur l'icône ❤️ sur les offres pour les ajouter à vos favoris
              </p>
            </div>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          <div className="text-sm text-gray-600 mb-4">
            {favorites.length} offre{favorites.length > 1 ? 's' : ''} favorite{favorites.length > 1 ? 's' : ''}
          </div>

          {favorites.map((favorite) => {
            const offer = favorite.job_offer
            if (!offer) return null

            return (
              <Card key={favorite.id} className="hover:shadow-md transition-shadow">
                <CardContent className="p-6">
                  <div className="flex gap-4">
                    {/* Logo */}
                    <div className="flex-shrink-0">
                      <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center text-white font-bold">
                        {offer.entreprise?.charAt(0) || 'E'}
                      </div>
                    </div>

                    {/* Contenu */}
                    <div className="flex-1">
                      <div className="flex items-start justify-between mb-2">
                        <div>
                          <div className="flex items-center gap-2 mb-1">
                            <h4 className="font-semibold text-gray-900">{offer.titre}</h4>
                            <button
                              onClick={() => removeFavorite(offer.id)}
                              className="transition-all hover:scale-110"
                              title="Retirer des favoris"
                            >
                              <Trash2 className="h-4 w-4 text-red-500 hover:text-red-700" />
                            </button>
                          </div>
                          <div className="flex items-center gap-3 text-sm text-gray-600">
                            <div className="flex items-center gap-1">
                              <Building2 className="h-3 w-3" />
                              {offer.entreprise}
                            </div>
                            <div className="flex items-center gap-1">
                              <MapPin className="h-3 w-3" />
                              {offer.ville}
                            </div>
                            <div className="flex items-center gap-1">
                              <Clock className="h-3 w-3" />
                              {offer.datePublication || offer.date_publication}
                            </div>
                          </div>
                        </div>
                        <div className="flex flex-col gap-1 items-end">
                          {offer.scoreML !== undefined && (
                            <Badge className={`${getScoreBadgeColor(offer.scoreML)} border`}>
                              {offer.scoreML}% match
                            </Badge>
                          )}
                          {offer.probabilite !== undefined && (
                            <Badge variant="secondary" className="text-xs">
                              {offer.probabilite}% acceptation
                            </Badge>
                          )}
                        </div>
                      </div>

                      {/* Compétences */}
                      {offer.competences && offer.competences.length > 0 && (
                        <div className="flex flex-wrap gap-2 mb-3">
                          {offer.competences.map((comp: string, idx: number) => (
                            <Badge key={idx} variant="outline" className="bg-green-50 text-green-700 border-green-200">
                              {comp}
                            </Badge>
                          ))}
                        </div>
                      )}

                      {/* Info et Actions */}
                      <div className="flex items-center justify-between">
                        <div className="text-sm">
                          <span className="font-semibold text-gray-900">{offer.salaire}</span>
                          <span className="text-gray-500"> • {offer.type}</span>
                        </div>
                        <div className="flex gap-2 flex-wrap">
                          <Button 
                            onClick={() => window.location.href = `/dashboard/interview-simulation?job_offer_id=${offer.id}`}
                            className="bg-purple-600 hover:bg-purple-700"
                            size="sm"
                          >
                            <Target className="mr-2 h-4 w-4" />
                            S'entraîner
                          </Button>
                          <Button 
                            onClick={() => window.location.href = `/dashboard/matching?job_offer_id=${offer.id}`}
                            variant="outline"
                            size="sm"
                          >
                            <TrendingUp className="mr-2 h-4 w-4" />
                            Analyser
                          </Button>
                          <Button 
                            onClick={() => window.location.href = `/dashboard/cover-letter?job_offer_id=${offer.id}`}
                            variant="outline"
                            size="sm"
                            className="border-green-200 text-green-700 hover:bg-green-50"
                          >
                            <FileText className="mr-2 h-4 w-4" />
                            Lettre
                          </Button>
                          <Button variant="outline" size="sm" asChild>
                            <a href={offer.url} target="_blank" rel="noopener noreferrer">
                              <ExternalLink className="mr-2 h-4 w-4" />
                              Voir l'offre
                            </a>
                          </Button>
                        </div>
                      </div>

                      {/* Date d'ajout */}
                      <div className="mt-3 pt-3 border-t text-xs text-gray-500">
                        Ajouté aux favoris le {new Date(favorite.created_at).toLocaleDateString('fr-FR', {
                          day: 'numeric',
                          month: 'long',
                          year: 'numeric'
                        })}
                      </div>
                    </div>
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

