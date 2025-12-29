"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Settings, Database, Shield, Bell } from "lucide-react"

export default function AdminSettingsPage() {
  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Paramètres</h1>
        <p className="text-gray-600">Configuration de la plateforme SmartHire</p>
      </div>

      {/* Settings Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Settings className="h-5 w-5 text-blue-600" />
              Paramètres Généraux
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600">Configuration générale de la plateforme</p>
            <p className="text-sm text-gray-500 mt-2">Fonctionnalité à venir...</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5 text-green-600" />
              Base de Données
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600">Gestion et maintenance de la base de données</p>
            <p className="text-sm text-gray-500 mt-2">Fonctionnalité à venir...</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="h-5 w-5 text-purple-600" />
              Sécurité
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600">Paramètres de sécurité et permissions</p>
            <p className="text-sm text-gray-500 mt-2">Fonctionnalité à venir...</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Bell className="h-5 w-5 text-orange-600" />
              Notifications
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-gray-600">Configuration des notifications système</p>
            <p className="text-sm text-gray-500 mt-2">Fonctionnalité à venir...</p>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

