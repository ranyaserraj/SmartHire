"use client"

import { useEffect, useState } from "react"
import { useRouter, useParams } from "next/navigation"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { 
  ArrowLeft, 
  User, 
  Mail, 
  Phone, 
  MapPin,
  Calendar,
  FileText,
  MessageSquare,
  TrendingUp,
  Heart,
  Save,
  UserCheck,
  UserX
} from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"

interface UserDetail {
  id: number
  email: string
  nom: string
  prenom: string
  telephone: string | null
  photo_profil: string | null
  ville_preferee: string | null
  salaire_minimum: number | null
  type_contrat_prefere: string | null
  secteur_activite: string | null
  accepte_teletravail: boolean
  role: string
  is_active: boolean
  created_at: string
  updated_at: string
  cv_count: number
  interview_count: number
  matching_count: number
  favorite_count: number
}

export default function UserDetailPage() {
  const router = useRouter()
  const params = useParams()
  const userId = params.id as string
  
  const [user, setUser] = useState<UserDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [editMode, setEditMode] = useState(false)

  useEffect(() => {
    loadUserDetail()
  }, [userId])

  const loadUserDetail = async () => {
    try {
      const token = localStorage.getItem("token")
      if (!token) return

      const response = await fetch(API_ENDPOINTS.ADMIN.USER_DETAIL(parseInt(userId)), {
        headers: {
          "Authorization": `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        setUser(data)
      } else if (response.status === 403) {
        router.push("/dashboard")
      }
    } catch (error) {
      console.error("Erreur lors du chargement de l'utilisateur:", error)
    } finally {
      setLoading(false)
    }
  }

  const handleUpdateUser = async () => {
    if (!user) return

    try {
      setSaving(true)
      const token = localStorage.getItem("token")
      if (!token) return

      const response = await fetch(API_ENDPOINTS.ADMIN.UPDATE_USER(user.id), {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`,
        },
        body: JSON.stringify({
          nom: user.nom,
          prenom: user.prenom,
          telephone: user.telephone,
          ville_preferee: user.ville_preferee,
          role: user.role,
          is_active: user.is_active,
        }),
      })

      if (response.ok) {
        const updatedUser = await response.json()
        setUser(updatedUser)
        setEditMode(false)
      }
    } catch (error) {
      console.error("Erreur lors de la mise à jour:", error)
    } finally {
      setSaving(false)
    }
  }

  const handleToggleStatus = async () => {
    if (!user) return

    try {
      const token = localStorage.getItem("token")
      if (!token) return

      const response = await fetch(API_ENDPOINTS.ADMIN.UPDATE_USER(user.id), {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`,
        },
        body: JSON.stringify({ is_active: !user.is_active }),
      })

      if (response.ok) {
        const updatedUser = await response.json()
        setUser(updatedUser)
      }
    } catch (error) {
      console.error("Erreur lors de la mise à jour du statut:", error)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Chargement...</p>
        </div>
      </div>
    )
  }

  if (!user) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600">Utilisateur non trouvé</p>
        <Button onClick={() => router.push("/admin/users")} className="mt-4">
          Retour à la liste
        </Button>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Button
            variant="outline"
            size="icon"
            onClick={() => router.push("/admin/users")}
          >
            <ArrowLeft className="h-5 w-5" />
          </Button>
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{user.prenom} {user.nom}</h1>
            <p className="text-gray-600">{user.email}</p>
          </div>
        </div>
        <div className="flex gap-2">
          {editMode ? (
            <>
              <Button
                variant="outline"
                onClick={() => {
                  setEditMode(false)
                  loadUserDetail()
                }}
              >
                Annuler
              </Button>
              <Button onClick={handleUpdateUser} disabled={saving}>
                <Save className="h-4 w-4 mr-2" />
                {saving ? "Enregistrement..." : "Enregistrer"}
              </Button>
            </>
          ) : (
            <Button onClick={() => setEditMode(true)}>
              Modifier
            </Button>
          )}
          <Button
            variant={user.is_active ? "destructive" : "default"}
            onClick={handleToggleStatus}
          >
            {user.is_active ? (
              <>
                <UserX className="h-4 w-4 mr-2" />
                Désactiver
              </>
            ) : (
              <>
                <UserCheck className="h-4 w-4 mr-2" />
                Activer
              </>
            )}
          </Button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-4">
              <div className="bg-purple-100 text-purple-600 p-3 rounded-lg">
                <FileText className="h-6 w-6" />
              </div>
              <div>
                <p className="text-sm text-gray-600">CVs</p>
                <p className="text-2xl font-bold">{user.cv_count}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-4">
              <div className="bg-orange-100 text-orange-600 p-3 rounded-lg">
                <MessageSquare className="h-6 w-6" />
              </div>
              <div>
                <p className="text-sm text-gray-600">Entretiens</p>
                <p className="text-2xl font-bold">{user.interview_count}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-4">
              <div className="bg-cyan-100 text-cyan-600 p-3 rounded-lg">
                <TrendingUp className="h-6 w-6" />
              </div>
              <div>
                <p className="text-sm text-gray-600">Matchings</p>
                <p className="text-2xl font-bold">{user.matching_count}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-4">
              <div className="bg-red-100 text-red-600 p-3 rounded-lg">
                <Heart className="h-6 w-6" />
              </div>
              <div>
                <p className="text-sm text-gray-600">Favoris</p>
                <p className="text-2xl font-bold">{user.favorite_count}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* User Information */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Personal Info */}
        <Card>
          <CardHeader>
            <CardTitle>Informations Personnelles</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="prenom">Prénom</Label>
              <Input
                id="prenom"
                value={user.prenom}
                onChange={(e) => setUser({ ...user, prenom: e.target.value })}
                disabled={!editMode}
              />
            </div>
            <div>
              <Label htmlFor="nom">Nom</Label>
              <Input
                id="nom"
                value={user.nom}
                onChange={(e) => setUser({ ...user, nom: e.target.value })}
                disabled={!editMode}
              />
            </div>
            <div>
              <Label htmlFor="email">Email</Label>
              <Input
                id="email"
                value={user.email}
                disabled
              />
            </div>
            <div>
              <Label htmlFor="telephone">Téléphone</Label>
              <Input
                id="telephone"
                value={user.telephone || ""}
                onChange={(e) => setUser({ ...user, telephone: e.target.value })}
                disabled={!editMode}
              />
            </div>
            <div>
              <Label htmlFor="ville">Ville</Label>
              <Input
                id="ville"
                value={user.ville_preferee || ""}
                onChange={(e) => setUser({ ...user, ville_preferee: e.target.value })}
                disabled={!editMode}
              />
            </div>
          </CardContent>
        </Card>

        {/* Account Info */}
        <Card>
          <CardHeader>
            <CardTitle>Informations du Compte</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="role">Rôle</Label>
              <select
                id="role"
                className="w-full border rounded-md px-3 py-2"
                value={user.role}
                onChange={(e) => setUser({ ...user, role: e.target.value })}
                disabled={!editMode}
              >
                <option value="candidat">Candidat</option>
                <option value="admin">Admin</option>
              </select>
            </div>
            <div>
              <Label>Statut</Label>
              <div className="mt-2">
                <Badge variant={user.is_active ? "default" : "destructive"}>
                  {user.is_active ? "Actif" : "Inactif"}
                </Badge>
              </div>
            </div>
            <div>
              <Label>Date d'inscription</Label>
              <div className="flex items-center gap-2 mt-2 text-gray-700">
                <Calendar className="h-4 w-4" />
                {new Date(user.created_at).toLocaleDateString('fr-FR', {
                  year: 'numeric',
                  month: 'long',
                  day: 'numeric'
                })}
              </div>
            </div>
            <div>
              <Label>Dernière mise à jour</Label>
              <div className="flex items-center gap-2 mt-2 text-gray-700">
                <Calendar className="h-4 w-4" />
                {new Date(user.updated_at).toLocaleDateString('fr-FR', {
                  year: 'numeric',
                  month: 'long',
                  day: 'numeric'
                })}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Employment Preferences */}
        <Card>
          <CardHeader>
            <CardTitle>Préférences d'Emploi</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Salaire minimum</Label>
              <p className="text-gray-700 mt-1">
                {user.salaire_minimum ? `${user.salaire_minimum} MAD` : "Non spécifié"}
              </p>
            </div>
            <div>
              <Label>Type de contrat</Label>
              <p className="text-gray-700 mt-1">
                {user.type_contrat_prefere || "Non spécifié"}
              </p>
            </div>
            <div>
              <Label>Secteur d'activité</Label>
              <p className="text-gray-700 mt-1">
                {user.secteur_activite || "Non spécifié"}
              </p>
            </div>
            <div>
              <Label>Télétravail</Label>
              <div className="mt-1">
                <Badge variant={user.accepte_teletravail ? "default" : "secondary"}>
                  {user.accepte_teletravail ? "Accepte" : "N'accepte pas"}
                </Badge>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

