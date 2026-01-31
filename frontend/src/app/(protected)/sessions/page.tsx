"use client";

// FIX: Ajouter fetchSessions dans les dépendances useEffect
import Button from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import api from "@/lib/api";
import { formatDate, formatDuration, getScoreColor } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";
import { Activity, ArrowLeft, Clock, TrendingUp } from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";

export default function SessionsListPage() {
  const router = useRouter();
  const { user } = useAuthStore();

  const [sessions, setSessions] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [filter, setFilter] = useState<
    "all" | "terminee" | "active" | "interrompue"
  >("all");

  // FIX: useCallback pour éviter warning ESLint
  const fetchSessions = useCallback(async () => {
    try {
      const endpoint =
        user?.role === "ADMIN" ? "/api/admin/sessions" : "/api/user/sessions";

      const { data } = await api.get(endpoint);
      setSessions(Array.isArray(data) ? data : data.sessions || []);
    } catch (error) {
      toast.error("Erreur lors du chargement des sessions");
    } finally {
      setIsLoading(false);
    }
  }, [user?.role]); // CHANGEMENT: Ajout dépendance

  useEffect(() => {
    fetchSessions();
  }, [fetchSessions]); // CHANGEMENT: Ajout fetchSessions

  const filteredSessions = sessions.filter((s) =>
    filter === "all" ? true : s.etat === filter,
  );

  const stats = {
    total: sessions.length,
    terminee: sessions.filter((s) => s.etat === "terminee").length,
    active: sessions.filter((s) => s.etat === "active").length,
    interrompue: sessions.filter((s) => s.etat === "interrompue").length,
    avgScore:
      sessions.length > 0
        ? sessions
            .filter((s) => s.score !== null && s.score !== undefined)
            .reduce((acc, s) => acc + (s.score || 0), 0) /
          sessions.filter((s) => s.score).length
        : 0,
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Chargement...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <Button
            variant="ghost"
            onClick={() => router.back()}
            className="mb-4"
          >
            <ArrowLeft className="w-4 h-4 mr-2" />
            Retour
          </Button>

          <h1 className="text-3xl font-bold text-gray-900">Mes sessions</h1>
          <p className="text-gray-500 mt-1">
            Historique complet de vos sessions de surveillance
          </p>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Statistiques */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
          <Card>
            <CardContent className="py-4">
              <div className="flex items-center gap-3">
                <Activity className="w-8 h-8 text-blue-600" />
                <div>
                  <p className="text-sm text-gray-500">Total</p>
                  <p className="text-2xl font-bold">{stats.total}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="py-4">
              <div className="flex items-center gap-3">
                <Clock className="w-8 h-8 text-green-600" />
                <div>
                  <p className="text-sm text-gray-500">Terminées</p>
                  <p className="text-2xl font-bold">{stats.terminee}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="py-4">
              <div className="flex items-center gap-3">
                <Activity className="w-8 h-8 text-blue-600" />
                <div>
                  <p className="text-sm text-gray-500">Actives</p>
                  <p className="text-2xl font-bold">{stats.active}</p>
                </div>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="py-4">
              <div className="flex items-center gap-3">
                <TrendingUp className="w-8 h-8 text-purple-600" />
                <div>
                  <p className="text-sm text-gray-500">Score moyen</p>
                  <p
                    className={`text-2xl font-bold ${getScoreColor(stats.avgScore)}`}
                  >
                    {Math.round(stats.avgScore)}%
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Filtres */}
        <Card className="mb-6">
          <CardContent className="py-4">
            <div className="flex gap-2">
              <Button
                variant={filter === "all" ? "primary" : "ghost"}
                onClick={() => setFilter("all")}
                size="sm"
              >
                Toutes ({sessions.length})
              </Button>
              <Button
                variant={filter === "terminee" ? "primary" : "ghost"}
                onClick={() => setFilter("terminee")}
                size="sm"
              >
                Terminées ({stats.terminee})
              </Button>
              <Button
                variant={filter === "active" ? "primary" : "ghost"}
                onClick={() => setFilter("active")}
                size="sm"
              >
                Actives ({stats.active})
              </Button>
              <Button
                variant={filter === "interrompue" ? "primary" : "ghost"}
                onClick={() => setFilter("interrompue")}
                size="sm"
              >
                Interrompues ({stats.interrompue})
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Liste des sessions */}
        <Card>
          <CardHeader>
            <CardTitle>
              {filteredSessions.length} session
              {filteredSessions.length > 1 ? "s" : ""}
            </CardTitle>
          </CardHeader>
          <CardContent>
            {filteredSessions.length === 0 ? (
              <p className="text-gray-500 text-center py-8">
                Aucune session trouvée
              </p>
            ) : (
              <div className="space-y-3">
                {filteredSessions.map((session) => {
                  const duree = session.fin
                    ? Math.round(
                        (new Date(session.fin).getTime() -
                          new Date(session.debut).getTime()) /
                          60000,
                      )
                    : null;

                  return (
                    <div
                      key={session.id}
                      onClick={() => router.push(`/sessions/${session.id}`)}
                      className="p-4 bg-gray-50 rounded-lg hover:bg-gray-100 cursor-pointer transition-colors"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex-1">
                          <div className="flex items-center gap-3 mb-2">
                            <span
                              className={`px-3 py-1 text-xs rounded-full font-semibold ${
                                session.etat === "terminee"
                                  ? "bg-green-100 text-green-700"
                                  : session.etat === "active"
                                    ? "bg-blue-100 text-blue-700"
                                    : "bg-red-100 text-red-700"
                              }`}
                            >
                              {session.etat}
                            </span>
                            <span className="text-sm text-gray-500">
                              Session #{session.id}
                            </span>
                          </div>

                          <p className="text-sm text-gray-600">
                            Début: {formatDate(session.debut)}
                          </p>

                          {duree && (
                            <p className="text-sm text-gray-600">
                              Durée: {formatDuration(duree)}
                            </p>
                          )}
                        </div>

                        {session.score !== null &&
                          session.score !== undefined && (
                            <div className="text-right">
                              <div
                                className={`text-3xl font-bold ${getScoreColor(session.score)}`}
                              >
                                {Math.round(session.score)}%
                              </div>
                              <p className="text-xs text-gray-500">Score</p>
                            </div>
                          )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
