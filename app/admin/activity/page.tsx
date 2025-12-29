"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { MessageSquare, TrendingUp, Users, FileText } from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"

interface RecentActivity {
  id: string
  type: string
  user_id: number
  user_name: string
  action: string
  details: string
  created_at: string
}

export default function AdminActivityPage() {
  const [activities, setActivities] = useState<RecentActivity[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadActivities()
  }, [])

  const loadActivities = async () => {
    try {
      const token = localStorage.getItem("token")
      if (!token) return

      const response = await fetch(`${API_ENDPOINTS.ADMIN.RECENT_ACTIVITY}?limit=50`, {
        headers: {
          "Authorization": `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        setActivities(data)
      }
    } catch (error) {
      console.error("Erreur lors du chargement des activités:", error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Chargement des activités...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Activité de la Plateforme</h1>
        <p className="text-gray-600">Toutes les activités récentes des utilisateurs</p>
      </div>

      {/* Activities */}
      <Card>
        <CardHeader>
          <CardTitle>Activités Récentes ({activities.length})</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {activities.length > 0 ? (
              activities.map((activity) => (
                <div
                  key={activity.id}
                  className="flex items-start gap-4 p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors border border-gray-200"
                >
                  <div className={`p-3 rounded-full ${
                    activity.type === 'interview' 
                      ? 'bg-orange-100 text-orange-600' 
                      : 'bg-cyan-100 text-cyan-600'
                  }`}>
                    {activity.type === 'interview' ? (
                      <MessageSquare className="h-6 w-6" />
                    ) : (
                      <TrendingUp className="h-6 w-6" />
                    )}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center text-sm font-semibold">
                          {activity.user_name.split(' ').map(n => n[0]).join('')}
                        </div>
                        <p className="font-semibold text-gray-900">{activity.user_name}</p>
                      </div>
                      <p className="text-sm text-gray-500">
                        {new Date(activity.created_at).toLocaleDateString('fr-FR', {
                          day: 'numeric',
                          month: 'short',
                          year: 'numeric',
                          hour: '2-digit',
                          minute: '2-digit'
                        })}
                      </p>
                    </div>
                    <p className="text-sm font-medium text-gray-700 mb-1">{activity.action}</p>
                    <p className="text-sm text-gray-600">{activity.details}</p>
                  </div>
                </div>
              ))
            ) : (
              <div className="text-center py-12">
                <div className="w-16 h-16 rounded-full bg-gray-100 text-gray-400 flex items-center justify-center mx-auto mb-4">
                  <FileText className="h-8 w-8" />
                </div>
                <p className="text-gray-600">Aucune activité récente</p>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

