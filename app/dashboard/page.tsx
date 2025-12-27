"use client"

import { useState, useEffect } from "react"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import CVUploadSection from "@/components/dashboard/cv-upload"
import CVVerificationForm from "@/components/dashboard/cv-verification-form"
import JobSearchTabs from "@/components/dashboard/job-search-tabs"
import { Card, CardContent } from "@/components/ui/card"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { toast } from "sonner"
import { Upload, List, FileText } from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"

interface CV {
  id: number
  nom_fichier: string
  competences_extraites: string[] | null
}

export default function DashboardPage() {
  const [uploadedCV, setUploadedCV] = useState<File | null>(null)
  const [jobOffer, setJobOffer] = useState("")
  const [showVerificationForm, setShowVerificationForm] = useState(false)
  const [cvData, setCvData] = useState<any>(null)
  const [isUploading, setIsUploading] = useState(false)
  
  // Nouveaux états pour la sélection de CV existants
  const [existingCVs, setExistingCVs] = useState<CV[]>([])
  const [selectedExistingCV, setSelectedExistingCV] = useState<string>("")
  const [uploadMode, setUploadMode] = useState<"upload" | "select">("upload")

  useEffect(() => {
    loadExistingCVs()
  }, [])

  const loadExistingCVs = async () => {
    try {
      const token = localStorage.getItem("token")
      if (!token) return

      const response = await fetch(API_ENDPOINTS.CVS.LIST, {
        headers: { Authorization: `Bearer ${token}` },
      })

      if (response.ok) {
        const data = await response.json()
        setExistingCVs(data || [])
      }
    } catch (error) {
      console.error("Error loading CVs:", error)
    }
  }

  const handleJobSelect = (jobText: string) => {
    setJobOffer(jobText)
  }

  const handleCVUpload = async (file: File) => {
    setUploadedCV(file)
    setIsUploading(true)

    try {
      const token = localStorage.getItem("token")
      if (!token) {
        toast.error("❌ Vous devez être connecté pour uploader un CV")
        setUploadedCV(null)
        setIsUploading(false)
        return
      }

      const formData = new FormData()
      formData.append("file", file)

      const response = await fetch("http://localhost:8000/api/v1/cvs/upload", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ detail: "Erreur inconnue" }))
        console.error("Upload error:", response.status, errorData)
        throw new Error(errorData.detail || `Erreur ${response.status}: ${response.statusText}`)
      }

      const data = await response.json()
      console.log("📥 Données reçues du backend:", data)
      console.log("📋 Extracted data:", data.extracted_data)
      setCvData(data)
      setShowVerificationForm(true)
      toast.success("✅ CV uploadé avec succès! Veuillez vérifier les informations.")
      
      // Recharger la liste des CVs
      loadExistingCVs()
    } catch (error) {
      console.error("Error uploading CV:", error)
      const errorMessage = error instanceof Error ? error.message : "Erreur lors de l'upload du CV"
      toast.error(`❌ ${errorMessage}`)
      setUploadedCV(null)
    } finally {
      setIsUploading(false)
    }
  }

  const handleVerificationSubmit = async (verifiedData: any) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/cvs/${cvData.id}/update-data`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${localStorage.getItem("token")}`,
        },
        body: JSON.stringify(verifiedData),
      })

      if (!response.ok) {
        throw new Error("Erreur lors de la mise à jour des données")
      }

      setShowVerificationForm(false)
      toast.success("✅ CV enregistré avec succès!")
      
      // Recharger la liste des CVs
      loadExistingCVs()
    } catch (error) {
      console.error("Error updating CV data:", error)
      throw error
    }
  }

  const handleCancelVerification = () => {
    setShowVerificationForm(false)
    setUploadedCV(null)
    setCvData(null)
  }

  const stats = [
    { label: "CVs analysés", value: "24" },
    { label: "Meilleur score", value: "92%" },
    { label: "Analyses ce mois", value: "8" },
  ]

  const handleAnalyze = () => {
    if (uploadedCV && jobOffer) {
      window.location.href = "/results"
    }
  }

  return (
    <ProtectedRoute>
      <DashboardLayout>
        {/* Stats */}
        {!showVerificationForm && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            {stats.map((stat, index) => (
              <Card key={index}>
                <CardContent className="p-6">
                  <p className="text-sm text-gray-600 mb-1">{stat.label}</p>
                  <p className="text-3xl font-bold text-gray-900">{stat.value}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        <div className="max-w-7xl mx-auto">
          {showVerificationForm && cvData ? (
            // Formulaire de vérification des données extraites
            <div className="py-8">
              <CVVerificationForm
                cvId={cvData.id}
                extractedData={cvData.extracted_data}
                onSubmit={handleVerificationSubmit}
                onCancel={handleCancelVerification}
              />
            </div>
          ) : (
            // Interface normale d'analyse de CV
            <>
              <div className="mb-8">
                <h2 className="text-2xl font-bold text-gray-900 mb-2">Analyse de CV</h2>
                <p className="text-gray-600">
                  Uploadez votre CV et une offre d'emploi pour obtenir un score de matching
                </p>
              </div>

              {/* Section Upload/Sélection CV avec Tabs */}
              <div className="mb-8">
                <Card>
                  <CardContent className="p-6">
                    <Tabs value={uploadMode} onValueChange={(value) => setUploadMode(value as "upload" | "select")}>
                      <TabsList className="grid w-full grid-cols-2 mb-6">
                        <TabsTrigger value="upload">
                          <Upload className="mr-2 h-4 w-4" />
                          Nouveau CV
                        </TabsTrigger>
                        <TabsTrigger value="select">
                          <List className="mr-2 h-4 w-4" />
                          CV Existant ({existingCVs.length})
                        </TabsTrigger>
                      </TabsList>

                      {/* Onglet Upload */}
                      <TabsContent value="upload" className="space-y-4">
                        <CVUploadSection 
                          uploadedCV={uploadedCV} 
                          onUpload={handleCVUpload}
                          isUploading={isUploading}
                        />
                      </TabsContent>

                      {/* Onglet Sélection */}
                      <TabsContent value="select" className="space-y-4">
                        {existingCVs.length === 0 ? (
                          <div className="text-center py-12 text-gray-500">
                            <FileText className="h-12 w-12 mx-auto mb-3 opacity-50" />
                            <p className="font-medium">Aucun CV disponible</p>
                            <p className="text-sm mt-2">Uploadez d'abord un CV dans l'onglet "Nouveau CV"</p>
                          </div>
                        ) : (
                          <div className="space-y-4">
                            <div>
                              <label className="text-sm font-medium text-gray-700 mb-2 block">
                                Sélectionnez un CV pour l'analyse de matching
                              </label>
                              <Select value={selectedExistingCV} onValueChange={setSelectedExistingCV}>
                                <SelectTrigger className="w-full">
                                  <SelectValue placeholder="Choisissez un CV..." />
                                </SelectTrigger>
                                <SelectContent>
                                  {existingCVs.map((cv) => (
                                    <SelectItem key={cv.id} value={cv.id.toString()}>
                                      <div className="flex items-center justify-between w-full">
                                        <span>{cv.nom_fichier}</span>
                                        {cv.competences_extraites && (
                                          <span className="text-xs text-gray-500 ml-2">
                                            ({cv.competences_extraites.length} compétences)
                                          </span>
                                        )}
                                      </div>
                                    </SelectItem>
                                  ))}
                                </SelectContent>
                              </Select>
                            </div>

                            {selectedExistingCV && (
                              <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
                                <div className="flex items-center gap-2 mb-2">
                                  <FileText className="h-5 w-5 text-blue-600" />
                                  <span className="font-medium text-blue-900">
                                    CV sélectionné : {existingCVs.find(cv => cv.id.toString() === selectedExistingCV)?.nom_fichier}
                                  </span>
                                </div>
                                <p className="text-sm text-blue-700">
                                  Ce CV sera utilisé pour l'analyse de matching avec les offres ci-dessous
                                </p>
                              </div>
                            )}
                          </div>
                        )}
                      </TabsContent>
                    </Tabs>
                  </CardContent>
                </Card>
              </div>

              {/* Job Search */}
              <div className="mb-8">
                <JobSearchTabs 
                  onJobSelect={handleJobSelect}
                  selectedCVId={uploadMode === "select" && selectedExistingCV ? parseInt(selectedExistingCV) : null}
                />
              </div>
            </>
          )}
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}
