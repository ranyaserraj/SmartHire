"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Checkbox } from "@/components/ui/checkbox"
import { Badge } from "@/components/ui/badge"
import { Textarea } from "@/components/ui/textarea"
import { Search, Building2, MapPin, TrendingUp, Clock, Briefcase, Loader2, ExternalLink, Target, Heart, FileText } from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

interface JobSearchTabsProps {
  onJobSelect: (jobText: string) => void
  selectedCVId?: number | null
}

export default function JobSearchTabs({ onJobSelect, selectedCVId }: JobSearchTabsProps) {
  const [recommendedOffers, setRecommendedOffers] = useState<any[]>([])
  const [searchResults, setSearchResults] = useState<any[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [manualInput, setManualInput] = useState("")
  const [recommendedLimit, setRecommendedLimit] = useState(10)
  const [favorites, setFavorites] = useState<Set<number>>(new Set())
  const [searchFilters, setSearchFilters] = useState({
    poste: "",
    ville: "",
    typeContrat: "",
    salaireMin: 0,
    remote: false,
  })
  
  // Charger les offres recommandées et les favoris au montage du composant
  useEffect(() => {
    loadRecommendedOffers()
    loadFavorites()
  }, [])
  
  const loadFavorites = async () => {
    const token = localStorage.getItem("token")
    if (!token) return
    
    try {
      const response = await fetch(API_ENDPOINTS.FAVORITES.LIST, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })
      
      if (response.ok) {
        const data = await response.json()
        const favoriteIds = new Set(data.map((fav: any) => fav.job_offer_id))
        setFavorites(favoriteIds)
      }
    } catch (error) {
      console.error("Erreur lors du chargement des favoris:", error)
    }
  }
  
  const toggleFavorite = async (jobOfferId: number, event: React.MouseEvent) => {
    event.stopPropagation()
    
    const token = localStorage.getItem("token")
    if (!token) {
      toast.error("Vous devez être connecté pour ajouter des favoris")
      return
    }
    
    try {
      const response = await fetch(API_ENDPOINTS.FAVORITES.TOGGLE(jobOfferId), {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (response.ok) {
        const data = await response.json()
        
        if (data.is_favorite) {
          setFavorites(prev => new Set([...prev, jobOfferId]))
          toast.success("Offre ajoutée aux favoris ❤️")
          // Recharger les offres pour mettre à jour le compteur
          loadRecommendedOffers(recommendedLimit)
        } else {
          setFavorites(prev => {
            const newSet = new Set(prev)
            newSet.delete(jobOfferId)
            return newSet
          })
          toast.info("Offre retirée des favoris")
          // Recharger les offres pour mettre à jour le compteur
          loadRecommendedOffers(recommendedLimit)
        }
      } else {
        toast.error("Erreur lors de la mise à jour des favoris")
      }
    } catch (error) {
      console.error("Erreur:", error)
      toast.error("Erreur lors de la mise à jour des favoris")
    }
  }
  
  const loadRecommendedOffers = async (limit?: number) => {
    setIsLoading(true)
    try {
      const currentLimit = limit || recommendedLimit
      const response = await fetch(`${API_ENDPOINTS.JOBS.BASE}/recommended?limit=${currentLimit}`)
      
      if (!response.ok) {
        throw new Error("Erreur lors du chargement des offres")
      }
      
      const data = await response.json()
      setRecommendedOffers(data)
      
      if (data.length === 0) {
        toast.info("Aucune offre disponible", {
          description: "Le scraping va collecter de nouvelles offres automatiquement"
        })
      } else if (limit && data.length > recommendedOffers.length) {
        toast.success(`${data.length} offres chargées`)
      }
    } catch (error) {
      console.error("Erreur:", error)
      toast.error("Impossible de charger les offres", {
        description: "Vérifiez que le backend est démarré"
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleAnalyzeOffer = (offerId: number) => {
    // Si un CV est sélectionné, l'inclure dans l'URL
    const cvParam = selectedCVId ? `&cv_id=${selectedCVId}` : ""
    window.location.href = `/dashboard/matching?job_offer_id=${offerId}${cvParam}`
  }

  const handleSearch = async () => {
    setIsLoading(true)
    try {
      const params = new URLSearchParams()
      
      // Ajouter les filtres seulement s'ils sont définis
      if (searchFilters.poste && searchFilters.poste.trim()) {
        params.append("poste", searchFilters.poste)
      }
      if (searchFilters.ville && searchFilters.ville.trim() && searchFilters.ville !== "all") {
        params.append("ville", searchFilters.ville)
      }
      if (searchFilters.typeContrat && searchFilters.typeContrat !== "all" && searchFilters.typeContrat !== "") {
        params.append("type_contrat", searchFilters.typeContrat.toUpperCase())
      }
      if (searchFilters.salaireMin && searchFilters.salaireMin > 0) {
        params.append("salaire_min", searchFilters.salaireMin.toString())
      }
      
      params.append("limit", "30")
      
      const response = await fetch(`${API_ENDPOINTS.JOBS.BASE}/search?${params.toString()}`)
      
      if (!response.ok) {
        throw new Error("Erreur lors de la recherche")
      }
      
      const data = await response.json()
      setSearchResults(data)
      
      if (data.length === 0) {
        toast.info("Aucune offre trouvée", {
          description: "Essayez de modifier vos critères de recherche"
        })
      } else {
        toast.success(`${data.length} offre${data.length > 1 ? 's' : ''} trouvée${data.length > 1 ? 's' : ''}`)
      }
    } catch (error) {
      console.error("Erreur:", error)
      toast.error("Erreur lors de la recherche", {
        description: "Vérifiez que le backend est démarré"
      })
    } finally {
      setIsLoading(false)
    }
  }

  const getScoreBadgeColor = (score: number) => {
    if (score >= 80) return "bg-green-100 text-green-700 border-green-300"
    if (score >= 60) return "bg-orange-100 text-orange-700 border-orange-300"
    return "bg-red-100 text-red-700 border-red-300"
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Recherche d'Offres Intelligente</CardTitle>
        <CardDescription>Trouvez les meilleures offres correspondant à votre profil</CardDescription>
      </CardHeader>
      <CardContent>
        <Tabs defaultValue="recommended" className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="recommended">Offres Recommandées</TabsTrigger>
            <TabsTrigger value="search">Rechercher</TabsTrigger>
            <TabsTrigger value="manual">Saisie manuelle</TabsTrigger>
          </TabsList>

          {/* Tab 1: Offres Recommandées */}
          <TabsContent value="recommended" className="space-y-4">
            <div className="text-center p-4 bg-blue-50 rounded-lg mb-4">
              <p className="text-sm text-blue-800">
                ✨ Basé sur votre CV, voici les 10 meilleures offres pour vous
              </p>
            </div>

            {/* Filtres rapides */}
            <div className="flex flex-wrap gap-2 mb-4">
              <Select>
                <SelectTrigger className="w-[180px]">
                  <SelectValue placeholder="Localisation" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Toutes</SelectItem>
                  <SelectItem value="casablanca">Casablanca</SelectItem>
                  <SelectItem value="rabat">Rabat</SelectItem>
                  <SelectItem value="tanger">Tanger</SelectItem>
                </SelectContent>
              </Select>

              <Select>
                <SelectTrigger className="w-[180px]">
                  <SelectValue placeholder="Type de contrat" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Tous</SelectItem>
                  <SelectItem value="cdi">CDI</SelectItem>
                  <SelectItem value="cdd">CDD</SelectItem>
                  <SelectItem value="stage">Stage</SelectItem>
                </SelectContent>
              </Select>

              <Select>
                <SelectTrigger className="w-[180px]">
                  <SelectValue placeholder="Salaire min" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="0">Tous</SelectItem>
                  <SelectItem value="10000">10000+ MAD</SelectItem>
                  <SelectItem value="15000">15000+ MAD</SelectItem>
                  <SelectItem value="20000">20000+ MAD</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Liste des offres */}
            <div className="space-y-4">
              {isLoading ? (
                <div className="flex items-center justify-center py-12">
                  <Loader2 className="h-8 w-8 animate-spin text-primary" />
                  <span className="ml-2 text-muted-foreground">Chargement des offres...</span>
                </div>
              ) : recommendedOffers.length === 0 ? (
                <div className="text-center py-12 text-muted-foreground">
                  <Briefcase className="h-12 w-12 mx-auto mb-4 opacity-50" />
                  <p>Aucune offre disponible pour le moment</p>
                  <p className="text-sm mt-2">Le système collecte automatiquement de nouvelles offres</p>
                </div>
              ) : (
                recommendedOffers.map((offer) => (
                <Card key={offer.id} className="hover:shadow-md transition-shadow">
                  <CardContent className="p-6">
                    <div className="flex gap-4">
                      {/* Logo */}
                      <div className="flex-shrink-0">
                        <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center text-white font-bold">
                          {offer.entreprise.charAt(0)}
                        </div>
                      </div>

                      {/* Contenu */}
                      <div className="flex-1">
                        <div className="flex items-start justify-between mb-2">
                          <div>
                            <div className="flex items-center gap-2 mb-1">
                              <h4 className="font-semibold text-gray-900">{offer.titre}</h4>
                              <button
                                onClick={(e) => toggleFavorite(offer.id, e)}
                                className="transition-all hover:scale-110"
                                title={favorites.has(offer.id) ? "Retirer des favoris" : "Ajouter aux favoris"}
                              >
                                <Heart 
                                  className={`h-5 w-5 ${favorites.has(offer.id) ? 'fill-red-500 text-red-500' : 'text-gray-400 hover:text-red-400'}`}
                                />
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
                                {offer.datePublication}
                              </div>
                            </div>
                          </div>
                          <div className="flex flex-col gap-1 items-end">
                            <Badge className={`${getScoreBadgeColor(offer.scoreML)} border`}>
                              {offer.scoreML}% match
                            </Badge>
                            <Badge variant="secondary" className="text-xs">
                              {offer.probabilite}% acceptation
                            </Badge>
                            {offer.favoris_count > 0 && (
                              <Badge variant="outline" className="text-xs text-red-500 border-red-200 bg-red-50">
                                <Heart className="h-3 w-3 mr-1 fill-red-500" />
                                {offer.favoris_count}
                              </Badge>
                            )}
                          </div>
                        </div>

                        {/* Compétences */}
                        <div className="flex flex-wrap gap-2 mb-3">
                          {offer.competences.map((comp, idx) => (
                            <Badge key={idx} variant="outline" className="bg-green-50 text-green-700 border-green-200">
                              {comp}
                            </Badge>
                          ))}
                        </div>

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
                            <Button onClick={() => handleAnalyzeOffer(offer.id)} variant="outline" size="sm">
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
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )))}
            </div>

            <div className="flex justify-center pt-4">
              <Button 
                variant="outline"
                onClick={() => {
                  const newLimit = recommendedLimit + 10
                  setRecommendedLimit(newLimit)
                  toast.info("Chargement de plus d'offres...")
                  loadRecommendedOffers(newLimit)
                }}
                disabled={isLoading}
              >
                {isLoading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Chargement...
                  </>
                ) : (
                  "Voir plus d'offres"
                )}
              </Button>
            </div>
          </TabsContent>

          {/* Tab 2: Rechercher */}
          <TabsContent value="search" className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="search-poste">Titre du poste</Label>
                <Input
                  id="search-poste"
                  placeholder="Ex: Développeur Full Stack"
                  value={searchFilters.poste}
                  onChange={(e) => setSearchFilters({ ...searchFilters, poste: e.target.value })}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="search-ville">Ville</Label>
                <Select value={searchFilters.ville} onValueChange={(value) => setSearchFilters({ ...searchFilters, ville: value })}>
                  <SelectTrigger>
                    <SelectValue placeholder="Toutes" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">Toutes</SelectItem>
                    <SelectItem value="Casablanca">Casablanca</SelectItem>
                    <SelectItem value="Rabat">Rabat</SelectItem>
                    <SelectItem value="Tanger">Tanger</SelectItem>
                    <SelectItem value="Marrakech">Marrakech</SelectItem>
                    <SelectItem value="Fès">Fès</SelectItem>
                    <SelectItem value="Mohammédia">Mohammédia</SelectItem>
                    <SelectItem value="Nouaceur">Nouaceur</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="search-contrat">Type de contrat</Label>
                <Select value={searchFilters.typeContrat} onValueChange={(value) => setSearchFilters({ ...searchFilters, typeContrat: value })}>
                  <SelectTrigger>
                    <SelectValue placeholder="Tous" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">Tous</SelectItem>
                    <SelectItem value="cdi">CDI</SelectItem>
                    <SelectItem value="cdd">CDD</SelectItem>
                    <SelectItem value="stage">Stage</SelectItem>
                    <SelectItem value="freelance">Freelance</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <Label htmlFor="search-salaire">Salaire minimum (MAD)</Label>
                <Input
                  id="search-salaire"
                  type="number"
                  placeholder="0"
                  value={searchFilters.salaireMin}
                  onChange={(e) => setSearchFilters({ ...searchFilters, salaireMin: parseInt(e.target.value) || 0 })}
                />
              </div>
            </div>

            <div className="flex items-center space-x-2">
              <Checkbox
                id="remote"
                checked={searchFilters.remote}
                onCheckedChange={(checked) => setSearchFilters({ ...searchFilters, remote: checked as boolean })}
              />
              <label htmlFor="remote" className="text-sm font-medium">
                Accepte télétravail
              </label>
            </div>

            <Button onClick={handleSearch} className="w-full" disabled={isLoading}>
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Recherche en cours...
                </>
              ) : (
                <>
                  <Search className="mr-2 h-4 w-4" />
                  Rechercher
                </>
              )}
            </Button>

            {/* Résultats de recherche */}
            {searchResults.length > 0 ? (
              <div className="space-y-4 mt-6">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold">
                    {searchResults.length} offres trouvées
                  </h3>
                  <Button 
                    variant="ghost" 
                    size="sm"
                    onClick={() => setSearchResults([])}
                  >
                    Effacer les résultats
                  </Button>
                </div>

                {searchResults.map((offer) => (
                  <Card key={offer.id} className="hover:shadow-md transition-shadow">
                    <CardContent className="p-6">
                      <div className="flex gap-4">
                        {/* Logo */}
                        <div className="flex-shrink-0">
                          <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center text-white font-bold">
                            {offer.entreprise.charAt(0)}
                          </div>
                        </div>

                        {/* Contenu */}
                        <div className="flex-1">
                          {/* Header */}
                          <div className="flex items-start justify-between mb-2">
                            <div>
                              <div className="flex items-center gap-2 mb-1">
                                <h3 className="font-semibold text-lg text-gray-900">{offer.titre}</h3>
                                <button
                                  onClick={(e) => toggleFavorite(offer.id, e)}
                                  className="transition-all hover:scale-110"
                                  title={favorites.has(offer.id) ? "Retirer des favoris" : "Ajouter aux favoris"}
                                >
                                  <Heart 
                                    className={`h-5 w-5 ${favorites.has(offer.id) ? 'fill-red-500 text-red-500' : 'text-gray-400 hover:text-red-400'}`}
                                  />
                                </button>
                              </div>
                              <div className="flex flex-wrap gap-3 text-sm text-gray-600">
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
                                  {offer.datePublication}
                                </div>
                              </div>
                            </div>
                            <div className="flex flex-col gap-1 items-end">
                              <Badge className={`${getScoreBadgeColor(offer.scoreML)} border`}>
                                {offer.scoreML}% match
                              </Badge>
                              <Badge variant="secondary" className="text-xs">
                                {offer.probabilite}% acceptation
                              </Badge>
                              {offer.favoris_count > 0 && (
                                <Badge variant="outline" className="text-xs text-red-500 border-red-200 bg-red-50">
                                  <Heart className="h-3 w-3 mr-1 fill-red-500" />
                                  {offer.favoris_count}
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
                              <Button onClick={() => handleAnalyzeOffer(offer.id)} variant="outline" size="sm">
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
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            ) : !isLoading && (
              <div className="text-center text-sm text-gray-500 mt-4">
                Utilisez les filtres pour affiner votre recherche
              </div>
            )}
          </TabsContent>

          {/* Tab 3: Saisie manuelle */}
          <TabsContent value="manual" className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="manual-input">Coller l'offre d'emploi ou l'URL</Label>
              <Textarea
                id="manual-input"
                placeholder="Collez ici le texte de l'offre d'emploi ou l'URL..."
                className="min-h-[200px]"
                value={manualInput}
                onChange={(e) => setManualInput(e.target.value)}
              />
            </div>
            <Button
              onClick={() => {
                if (manualInput) {
                  onJobSelect(manualInput)
                  toast.success("Offre saisie avec succès")
                }
              }}
              disabled={!manualInput}
              className="w-full"
            >
              Utiliser cette offre
            </Button>
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  )
}


