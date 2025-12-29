"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { 
  Users, 
  FileText, 
  Briefcase, 
  MessageSquare,
  TrendingUp,
  UserCheck,
  Heart,
  Activity
} from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from "recharts"

interface SystemStats {
  total_users: number
  active_users: number
  total_cvs: number
  total_interviews: number
  total_matchings: number
  total_job_offers: number
  total_favorites: number
  users_this_month: number
  interviews_this_month: number
  matchings_this_month: number
}

interface RecentActivity {
  id: string
  type: string
  user_id: number
  user_name: string
  action: string
  details: string
  created_at: string
}

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444']

export default function AdminDashboard() {
  const [stats, setStats] = useState<SystemStats | null>(null)
  const [recentActivity, setRecentActivity] = useState<RecentActivity[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    try {
      const token = localStorage.getItem("token")
      if (!token) return

      // Charger les statistiques
      const statsResponse = await fetch(API_ENDPOINTS.ADMIN.STATS, {
        headers: {
          "Authorization": `Bearer ${token}`,
        },
      })

      if (statsResponse.ok) {
        const statsData = await statsResponse.json()
        setStats(statsData)
      }

      // Charger l'activité récente
      const activityResponse = await fetch(API_ENDPOINTS.ADMIN.RECENT_ACTIVITY, {
        headers: {
          "Authorization": `Bearer ${token}`,
        },
      })

      if (activityResponse.ok) {
        const activityData = await activityResponse.json()
        setRecentActivity(activityData)
      }
    } catch (error) {
      console.error("Erreur lors du chargement du dashboard:", error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Chargement du dashboard...</p>
        </div>
      </div>
    )
  }

  const statCards = [
    {
      title: "Utilisateurs Totaux",
      value: stats?.total_users || 0,
      icon: Users,
      color: "text-blue-600",
      bgColor: "bg-blue-50",
      change: `+${stats?.users_this_month || 0} ce mois`
    },
    {
      title: "Utilisateurs Actifs",
      value: stats?.active_users || 0,
      icon: UserCheck,
      color: "text-green-600",
      bgColor: "bg-green-50",
      change: `${stats ? Math.round((stats.active_users / stats.total_users) * 100) : 0}% actifs`
    },
    {
      title: "CVs Uploadés",
      value: stats?.total_cvs || 0,
      icon: FileText,
      color: "text-purple-600",
      bgColor: "bg-purple-50",
      change: "Total"
    },
    {
      title: "Entretiens",
      value: stats?.total_interviews || 0,
      icon: MessageSquare,
      color: "text-orange-600",
      bgColor: "bg-orange-50",
      change: `+${stats?.interviews_this_month || 0} ce mois`
    },
    {
      title: "Matchings",
      value: stats?.total_matchings || 0,
      icon: TrendingUp,
      color: "text-cyan-600",
      bgColor: "bg-cyan-50",
      change: `+${stats?.matchings_this_month || 0} ce mois`
    },
    {
      title: "Offres d'Emploi",
      value: stats?.total_job_offers || 0,
      icon: Briefcase,
      color: "text-indigo-600",
      bgColor: "bg-indigo-50",
      change: "Disponibles"
    },
    {
      title: "Favoris",
      value: stats?.total_favorites || 0,
      icon: Heart,
      color: "text-red-600",
      bgColor: "bg-red-50",
      change: "Total"
    },
  ]

  // Données pour le graphique d'activité mensuelle
  const monthlyData = [
    { name: 'Utilisateurs', value: stats?.users_this_month || 0 },
    { name: 'Entretiens', value: stats?.interviews_this_month || 0 },
    { name: 'Matchings', value: stats?.matchings_this_month || 0 },
  ]

  // Données pour le pie chart
  const pieData = [
    { name: 'CVs', value: stats?.total_cvs || 0 },
    { name: 'Entretiens', value: stats?.total_interviews || 0 },
    { name: 'Matchings', value: stats?.total_matchings || 0 },
    { name: 'Favoris', value: stats?.total_favorites || 0 },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Dashboard Administrateur</h1>
        <p className="text-gray-600">Vue d'ensemble de la plateforme SmartHire</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((card, index) => (
          <Card key={index} className="hover:shadow-lg transition-shadow">
            <CardContent className="p-6">
              <div className="flex items-center justify-between mb-4">
                <div className={`${card.bgColor} ${card.color} p-3 rounded-lg`}>
                  <card.icon className="h-6 w-6" />
                </div>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-600 mb-1">{card.title}</p>
                <p className="text-3xl font-bold text-gray-900 mb-1">{card.value}</p>
                <p className="text-xs text-gray-500">{card.change}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Bar Chart */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Activity className="h-5 w-5 text-blue-600" />
              Activité ce Mois
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={monthlyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Pie Chart */}
        <Card>
          <CardHeader>
            <CardTitle>Distribution des Activités</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Recent Activity */}
      <Card>
        <CardHeader>
          <CardTitle>Activité Récente</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {recentActivity.length > 0 ? (
              recentActivity.map((activity) => (
                <div
                  key={activity.id}
                  className="flex items-start gap-4 p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                >
                  <div className={`p-2 rounded-full ${
                    activity.type === 'interview' ? 'bg-orange-100 text-orange-600' : 'bg-cyan-100 text-cyan-600'
                  }`}>
                    {activity.type === 'interview' ? (
                      <MessageSquare className="h-5 w-5" />
                    ) : (
                      <TrendingUp className="h-5 w-5" />
                    )}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <p className="font-semibold text-gray-900">{activity.user_name}</p>
                      <p className="text-xs text-gray-500">
                        {new Date(activity.created_at).toLocaleDateString('fr-FR')}
                      </p>
                    </div>
                    <p className="text-sm text-gray-700 mb-1">{activity.action}</p>
                    <p className="text-xs text-gray-600">{activity.details}</p>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-center text-gray-500 py-8">Aucune activité récente</p>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

