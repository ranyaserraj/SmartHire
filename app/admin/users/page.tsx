"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Label } from "@/components/ui/label"
import { 
  Search, 
  Eye, 
  UserCheck, 
  UserX,
  Filter,
  ChevronLeft,
  ChevronRight,
  UserPlus,
  X
} from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"

interface User {
  id: number
  email: string
  nom: string
  prenom: string
  role: string
  is_active: boolean
  created_at: string
  cv_count: number
  interview_count: number
}

export default function AdminUsersPage() {
  const router = useRouter()
  const [users, setUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState("")
  const [roleFilter, setRoleFilter] = useState<string | null>(null)
  const [statusFilter, setStatusFilter] = useState<boolean | null>(null)
  const [page, setPage] = useState(0)
  const limit = 20
  
  // Modal d'ajout d'utilisateur
  const [showAddModal, setShowAddModal] = useState(false)
  const [creating, setCreating] = useState(false)
  const [newUser, setNewUser] = useState({
    email: "",
    password: "",
    nom: "",
    prenom: "",
    telephone: "",
    ville_preferee: "",
    role: "candidat",
    is_active: true
  })

  useEffect(() => {
    loadUsers()
  }, [search, roleFilter, statusFilter, page])

  const loadUsers = async () => {
    try {
      const token = localStorage.getItem("token")
      if (!token) return

      const params = new URLSearchParams({
        skip: (page * limit).toString(),
        limit: limit.toString(),
      })

      if (search) params.append("search", search)
      if (roleFilter) params.append("role", roleFilter)
      if (statusFilter !== null) params.append("is_active", statusFilter.toString())

      const response = await fetch(`${API_ENDPOINTS.ADMIN.USERS}?${params}`, {
        headers: {
          "Authorization": `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        setUsers(data)
      } else if (response.status === 403) {
        router.push("/dashboard")
      }
    } catch (error) {
      console.error("Erreur lors du chargement des utilisateurs:", error)
    } finally {
      setLoading(false)
    }
  }

  const handleToggleStatus = async (userId: number, currentStatus: boolean) => {
    try {
      const token = localStorage.getItem("token")
      if (!token) return

      const response = await fetch(API_ENDPOINTS.ADMIN.UPDATE_USER(userId), {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`,
        },
        body: JSON.stringify({ is_active: !currentStatus }),
      })

      if (response.ok) {
        loadUsers()
      }
    } catch (error) {
      console.error("Erreur lors de la mise à jour du statut:", error)
    }
  }

  const handleCreateUser = async () => {
    try {
      // Validation
      if (!newUser.email || !newUser.password || !newUser.nom || !newUser.prenom) {
        alert("Veuillez remplir tous les champs obligatoires")
        return
      }

      setCreating(true)
      const token = localStorage.getItem("token")
      if (!token) return

      const response = await fetch(API_ENDPOINTS.ADMIN.CREATE_USER, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`,
        },
        body: JSON.stringify(newUser),
      })

      if (response.ok) {
        // Réinitialiser le formulaire
        setNewUser({
          email: "",
          password: "",
          nom: "",
          prenom: "",
          telephone: "",
          ville_preferee: "",
          role: "candidat",
          is_active: true
        })
        setShowAddModal(false)
        loadUsers()
        alert("Utilisateur créé avec succès!")
      } else {
        const error = await response.json()
        alert(error.detail || "Erreur lors de la création de l'utilisateur")
      }
    } catch (error) {
      console.error("Erreur lors de la création de l'utilisateur:", error)
      alert("Erreur lors de la création de l'utilisateur")
    } finally {
      setCreating(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Chargement des utilisateurs...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Gestion des Utilisateurs</h1>
          <p className="text-gray-600">Gérez tous les utilisateurs de la plateforme</p>
        </div>
        <Button onClick={() => setShowAddModal(true)} className="gap-2">
          <UserPlus className="h-5 w-5" />
          Ajouter un utilisateur
        </Button>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="p-6">
          <div className="flex flex-col md:flex-row gap-4">
            {/* Search */}
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
                <Input
                  placeholder="Rechercher par nom, prénom ou email..."
                  value={search}
                  onChange={(e) => {
                    setSearch(e.target.value)
                    setPage(0)
                  }}
                  className="pl-10"
                />
              </div>
            </div>

            {/* Role Filter */}
            <div className="flex gap-2">
              <Button
                variant={roleFilter === null ? "default" : "outline"}
                onClick={() => setRoleFilter(null)}
                size="sm"
              >
                Tous
              </Button>
              <Button
                variant={roleFilter === "candidat" ? "default" : "outline"}
                onClick={() => setRoleFilter("candidat")}
                size="sm"
              >
                Candidats
              </Button>
              <Button
                variant={roleFilter === "admin" ? "default" : "outline"}
                onClick={() => setRoleFilter("admin")}
                size="sm"
              >
                Admins
              </Button>
            </div>

            {/* Status Filter */}
            <div className="flex gap-2">
              <Button
                variant={statusFilter === null ? "default" : "outline"}
                onClick={() => setStatusFilter(null)}
                size="sm"
              >
                Tous
              </Button>
              <Button
                variant={statusFilter === true ? "default" : "outline"}
                onClick={() => setStatusFilter(true)}
                size="sm"
              >
                Actifs
              </Button>
              <Button
                variant={statusFilter === false ? "default" : "outline"}
                onClick={() => setStatusFilter(false)}
                size="sm"
              >
                Inactifs
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Users List */}
      <Card>
        <CardHeader>
          <CardTitle>Utilisateurs ({users.length})</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Utilisateur</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Email</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Rôle</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Statut</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Activité</th>
                  <th className="text-left py-3 px-4 font-semibold text-gray-700">Date d'inscription</th>
                  <th className="text-right py-3 px-4 font-semibold text-gray-700">Actions</th>
                </tr>
              </thead>
              <tbody>
                {users.map((user) => (
                  <tr key={user.id} className="border-b hover:bg-gray-50">
                    <td className="py-4 px-4">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center font-semibold">
                          {user.prenom[0]}{user.nom[0]}
                        </div>
                        <div>
                          <p className="font-medium text-gray-900">{user.prenom} {user.nom}</p>
                        </div>
                      </div>
                    </td>
                    <td className="py-4 px-4 text-gray-700">{user.email}</td>
                    <td className="py-4 px-4">
                      <Badge variant={user.role === "admin" ? "default" : "secondary"}>
                        {user.role === "admin" ? "Admin" : "Candidat"}
                      </Badge>
                    </td>
                    <td className="py-4 px-4">
                      <Badge variant={user.is_active ? "default" : "destructive"}>
                        {user.is_active ? "Actif" : "Inactif"}
                      </Badge>
                    </td>
                    <td className="py-4 px-4 text-sm text-gray-600">
                      {user.cv_count} CVs • {user.interview_count} Entretiens
                    </td>
                    <td className="py-4 px-4 text-sm text-gray-600">
                      {new Date(user.created_at).toLocaleDateString('fr-FR')}
                    </td>
                    <td className="py-4 px-4">
                      <div className="flex items-center justify-end gap-2">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => router.push(`/admin/users/${user.id}`)}
                        >
                          <Eye className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleToggleStatus(user.id, user.is_active)}
                          className={user.is_active ? "text-red-600 hover:text-red-700" : "text-green-600 hover:text-green-700"}
                        >
                          {user.is_active ? (
                            <UserX className="h-4 w-4" />
                          ) : (
                            <UserCheck className="h-4 w-4" />
                          )}
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="flex items-center justify-between mt-6">
            <Button
              variant="outline"
              onClick={() => setPage(page - 1)}
              disabled={page === 0}
            >
              <ChevronLeft className="h-4 w-4 mr-2" />
              Précédent
            </Button>
            <span className="text-sm text-gray-600">Page {page + 1}</span>
            <Button
              variant="outline"
              onClick={() => setPage(page + 1)}
              disabled={users.length < limit}
            >
              Suivant
              <ChevronRight className="h-4 w-4 ml-2" />
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Modal d'ajout d'utilisateur */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <Card className="w-full max-w-2xl max-h-[90vh] overflow-y-auto">
            <CardHeader className="flex flex-row items-center justify-between border-b">
              <CardTitle>Ajouter un nouvel utilisateur</CardTitle>
              <Button
                variant="ghost"
                size="icon"
                onClick={() => setShowAddModal(false)}
              >
                <X className="h-5 w-5" />
              </Button>
            </CardHeader>
            <CardContent className="p-6 space-y-4">
              <div className="grid grid-cols-2 gap-4">
                {/* Prénom */}
                <div className="space-y-2">
                  <Label htmlFor="prenom">Prénom *</Label>
                  <Input
                    id="prenom"
                    placeholder="Jean"
                    value={newUser.prenom}
                    onChange={(e) => setNewUser({ ...newUser, prenom: e.target.value })}
                  />
                </div>

                {/* Nom */}
                <div className="space-y-2">
                  <Label htmlFor="nom">Nom *</Label>
                  <Input
                    id="nom"
                    placeholder="Dupont"
                    value={newUser.nom}
                    onChange={(e) => setNewUser({ ...newUser, nom: e.target.value })}
                  />
                </div>
              </div>

              {/* Email */}
              <div className="space-y-2">
                <Label htmlFor="email">Email *</Label>
                <Input
                  id="email"
                  type="email"
                  placeholder="jean.dupont@exemple.com"
                  value={newUser.email}
                  onChange={(e) => setNewUser({ ...newUser, email: e.target.value })}
                />
              </div>

              {/* Mot de passe */}
              <div className="space-y-2">
                <Label htmlFor="password">Mot de passe *</Label>
                <Input
                  id="password"
                  type="password"
                  placeholder="Minimum 6 caractères"
                  value={newUser.password}
                  onChange={(e) => setNewUser({ ...newUser, password: e.target.value })}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                {/* Téléphone */}
                <div className="space-y-2">
                  <Label htmlFor="telephone">Téléphone</Label>
                  <Input
                    id="telephone"
                    placeholder="+212 6XX XX XX XX"
                    value={newUser.telephone}
                    onChange={(e) => setNewUser({ ...newUser, telephone: e.target.value })}
                  />
                </div>

                {/* Ville */}
                <div className="space-y-2">
                  <Label htmlFor="ville">Ville</Label>
                  <Input
                    id="ville"
                    placeholder="Casablanca"
                    value={newUser.ville_preferee}
                    onChange={(e) => setNewUser({ ...newUser, ville_preferee: e.target.value })}
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                {/* Rôle */}
                <div className="space-y-2">
                  <Label htmlFor="role">Rôle</Label>
                  <select
                    id="role"
                    className="w-full border rounded-md px-3 py-2"
                    value={newUser.role}
                    onChange={(e) => setNewUser({ ...newUser, role: e.target.value })}
                  >
                    <option value="candidat">Candidat</option>
                    <option value="admin">Admin</option>
                  </select>
                </div>

                {/* Statut */}
                <div className="space-y-2">
                  <Label htmlFor="is_active">Statut</Label>
                  <select
                    id="is_active"
                    className="w-full border rounded-md px-3 py-2"
                    value={newUser.is_active ? "true" : "false"}
                    onChange={(e) => setNewUser({ ...newUser, is_active: e.target.value === "true" })}
                  >
                    <option value="true">Actif</option>
                    <option value="false">Inactif</option>
                  </select>
                </div>
              </div>

              <div className="flex justify-end gap-3 pt-4 border-t">
                <Button
                  variant="outline"
                  onClick={() => setShowAddModal(false)}
                  disabled={creating}
                >
                  Annuler
                </Button>
                <Button
                  onClick={handleCreateUser}
                  disabled={creating}
                >
                  {creating ? "Création..." : "Créer l'utilisateur"}
                </Button>
              </div>

              <p className="text-xs text-gray-500">* Champs obligatoires</p>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}

