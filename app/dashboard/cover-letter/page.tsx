"use client"

import { useState, useEffect } from "react"
import { useSearchParams } from "next/navigation"
import { DashboardLayout } from "@/components/layouts/DashboardLayout"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Badge } from "@/components/ui/badge"
import { Textarea } from "@/components/ui/textarea"
import { FileText, Copy, Download, Mail, HelpCircle, Loader2, Sparkles, CheckCircle2 } from "lucide-react"
import { toast } from "sonner"
import { API_ENDPOINTS } from "@/lib/config"

interface CoverLetterData {
  formal_version: string
  dynamic_version: string
  creative_version: string
  email_template: {
    subject: string
    body: string
  }
  interview_questions: Array<{
    question: string
    suggestion: string
  }>
  offer_title: string
  offer_company: string
}

export default function CoverLetterPage() {
  const searchParams = useSearchParams()
  const jobOfferId = searchParams.get("job_offer_id")
  const cvId = searchParams.get("cv_id")
  
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [coverLetter, setCoverLetter] = useState<CoverLetterData | null>(null)
  const [selectedVersion, setSelectedVersion] = useState("formal")
  const [editedContent, setEditedContent] = useState("")
  const [isEditing, setIsEditing] = useState(false)

  useEffect(() => {
    if (jobOfferId) {
      generateCoverLetter()
    } else {
      toast.error("Aucune offre sélectionnée")
      setLoading(false)
    }
  }, [jobOfferId, cvId])

  const generateCoverLetter = async () => {
    setLoading(true)
    setGenerating(true)
    
    const token = localStorage.getItem("token")
    if (!token) {
      toast.error("Vous devez être connecté")
      setLoading(false)
      setGenerating(false)
      return
    }

    try {
      const requestBody: any = {
        job_offer_id: parseInt(jobOfferId!)
      }
      
      if (cvId) {
        requestBody.cv_id = parseInt(cvId)
      }

      const response = await fetch(API_ENDPOINTS.COVER_LETTER.GENERATE, {
        method: "POST",
        headers: {
          "Authorization": `Bearer ${token}`,
          "Content-Type": "application/json"
        },
        body: JSON.stringify(requestBody)
      })

      if (!response.ok) {
        throw new Error("Erreur lors de la génération")
      }

      const data = await response.json()
      setCoverLetter(data)
      setEditedContent(data.formal_version)
      toast.success("Lettre de motivation générée avec succès ! 🎉")
    } catch (error) {
      console.error("Erreur:", error)
      toast.error("Erreur lors de la génération de la lettre")
    } finally {
      setLoading(false)
      setGenerating(false)
    }
  }

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
    toast.success("Copié dans le presse-papiers !")
  }

  const downloadAsText = (text: string, filename: string) => {
    const element = document.createElement("a")
    const file = new Blob([text], { type: "text/plain" })
    element.href = URL.createObjectURL(file)
    element.download = filename
    document.body.appendChild(element)
    element.click()
    document.body.removeChild(element)
    toast.success("Lettre téléchargée !")
  }

  const getCurrentContent = () => {
    if (isEditing) return editedContent
    
    switch (selectedVersion) {
      case "formal":
        return coverLetter?.formal_version || ""
      case "dynamic":
        return coverLetter?.dynamic_version || ""
      case "creative":
        return coverLetter?.creative_version || ""
      default:
        return ""
    }
  }

  const handleVersionChange = (version: string) => {
    setSelectedVersion(version)
    setIsEditing(false)
    
    switch (version) {
      case "formal":
        setEditedContent(coverLetter?.formal_version || "")
        break
      case "dynamic":
        setEditedContent(coverLetter?.dynamic_version || "")
        break
      case "creative":
        setEditedContent(coverLetter?.creative_version || "")
        break
    }
  }

  const startEditing = () => {
    setIsEditing(true)
    setEditedContent(getCurrentContent())
  }

  if (loading || generating) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="flex items-center justify-center min-h-screen">
            <div className="text-center">
              <Loader2 className="h-12 w-12 animate-spin text-blue-600 mx-auto mb-4" />
              <h3 className="text-xl font-semibold mb-2">Génération de votre lettre de motivation...</h3>
              <p className="text-gray-600">Intelligence artificielle en action ✨</p>
            </div>
          </div>
        </DashboardLayout>
      </ProtectedRoute>
    )
  }

  if (!coverLetter) {
    return (
      <ProtectedRoute>
        <DashboardLayout>
          <div className="p-6 max-w-7xl mx-auto">
            <Card>
              <CardContent className="py-12">
                <div className="text-center text-gray-500">
                  <FileText className="h-16 w-16 mx-auto mb-4 opacity-30" />
                  <p className="text-lg font-semibold mb-2">Aucune lettre générée</p>
                  <p className="text-sm">Une erreur s'est produite</p>
                </div>
              </CardContent>
            </Card>
          </div>
        </DashboardLayout>
      </ProtectedRoute>
    )
  }

  return (
    <ProtectedRoute>
      <DashboardLayout>
        <div className="p-6 max-w-7xl mx-auto">
          {/* En-tête */}
          <div className="mb-6">
            <div className="flex items-center gap-3 mb-2">
              <Sparkles className="h-8 w-8 text-yellow-500" />
              <h1 className="text-3xl font-bold">Lettre de Motivation</h1>
            </div>
            <p className="text-gray-600">
              Pour le poste de <span className="font-semibold">{coverLetter.offer_title}</span> chez{" "}
              <span className="font-semibold">{coverLetter.offer_company}</span>
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Colonne principale - Lettre */}
            <div className="lg:col-span-2">
              <Card>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle>Votre Lettre de Motivation</CardTitle>
                      <CardDescription>Choisissez un style et personnalisez si nécessaire</CardDescription>
                    </div>
                    <Badge variant="outline" className="text-green-600 border-green-200 bg-green-50">
                      <CheckCircle2 className="mr-1 h-3 w-3" />
                      Générée par IA
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent>
                  {/* Sélecteur de version */}
                  <Tabs value={selectedVersion} onValueChange={handleVersionChange} className="mb-4">
                    <TabsList className="grid w-full grid-cols-3">
                      <TabsTrigger value="formal">
                        📝 Formelle
                      </TabsTrigger>
                      <TabsTrigger value="dynamic">
                        ⚡ Dynamique
                      </TabsTrigger>
                      <TabsTrigger value="creative">
                        🎨 Créative
                      </TabsTrigger>
                    </TabsList>
                  </Tabs>

                  {/* Contenu de la lettre */}
                  <div className="mb-4">
                    {isEditing ? (
                      <Textarea
                        value={editedContent}
                        onChange={(e) => setEditedContent(e.target.value)}
                        className="min-h-[500px] font-mono text-sm"
                      />
                    ) : (
                      <div className="bg-gray-50 p-6 rounded-lg border min-h-[500px] whitespace-pre-wrap font-serif">
                        {getCurrentContent()}
                      </div>
                    )}
                  </div>

                  {/* Boutons d'action */}
                  <div className="flex gap-2 flex-wrap">
                    {!isEditing ? (
                      <Button onClick={startEditing} variant="outline">
                        <FileText className="mr-2 h-4 w-4" />
                        Éditer
                      </Button>
                    ) : (
                      <Button onClick={() => setIsEditing(false)} variant="outline">
                        <CheckCircle2 className="mr-2 h-4 w-4" />
                        Terminer l'édition
                      </Button>
                    )}
                    <Button onClick={() => copyToClipboard(getCurrentContent())} variant="outline">
                      <Copy className="mr-2 h-4 w-4" />
                      Copier
                    </Button>
                    <Button 
                      onClick={() => downloadAsText(getCurrentContent(), `lettre_motivation_${coverLetter.offer_company}.txt`)}
                      variant="outline"
                    >
                      <Download className="mr-2 h-4 w-4" />
                      Télécharger
                    </Button>
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* Colonne secondaire - Email et Questions */}
            <div className="space-y-6">
              {/* Template Email */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Mail className="h-5 w-5" />
                    Email d'accompagnement
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div>
                    <label className="text-sm font-semibold text-gray-700">Objet :</label>
                    <div className="mt-1 p-2 bg-gray-50 rounded border text-sm">
                      {coverLetter.email_template.subject}
                    </div>
                  </div>
                  <div>
                    <label className="text-sm font-semibold text-gray-700">Corps :</label>
                    <div className="mt-1 p-2 bg-gray-50 rounded border text-sm whitespace-pre-wrap max-h-48 overflow-y-auto">
                      {coverLetter.email_template.body}
                    </div>
                  </div>
                  <Button 
                    onClick={() => copyToClipboard(`${coverLetter.email_template.subject}\n\n${coverLetter.email_template.body}`)}
                    variant="outline"
                    size="sm"
                    className="w-full"
                  >
                    <Copy className="mr-2 h-4 w-4" />
                    Copier l'email
                  </Button>
                </CardContent>
              </Card>

              {/* Questions d'entretien */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <HelpCircle className="h-5 w-5" />
                    Préparation Entretien
                  </CardTitle>
                  <CardDescription>Questions probables et suggestions</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4 max-h-96 overflow-y-auto">
                    {coverLetter.interview_questions.map((item, index) => (
                      <div key={index} className="border-l-4 border-blue-500 pl-3 py-2">
                        <p className="font-semibold text-sm mb-1">{item.question}</p>
                        <p className="text-xs text-gray-600 italic">{item.suggestion}</p>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </DashboardLayout>
    </ProtectedRoute>
  )
}

