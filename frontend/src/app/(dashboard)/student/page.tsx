"use client";

// DÉPLACÉ dans route group (dashboard)
import Navbar from "@/components/layout/Navbar";
import Button from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import api from "@/lib/api";
import { formatDate, formatDuration, getScoreColor } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";
import {
  AlertCircle,
  BookOpen,
  Calendar,
  Clock,
  Play,
  TrendingUp,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";

export default function StudentDashboard() {
  const router = useRouter();
  const { user } = useAuthStore();
  const [dashboardData, setDashboardData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  const fetchDashboard = useCallback(async () => {
    try {
      const { data } = await api.get("/api/user/dashboard");
      setDashboardData(data);
    } catch (error) {
      toast.error("Erreur lors du chargement du dashboard");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  const handleStartSession = (evaluationId: number) => {
    router.push(`/sessions/live?evaluation_id=${evaluationId}`);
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

  if (!dashboardData) return null;

  const stats = dashboardData.statistics;

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Bonjour, {user?.name}
              </h1>
              <p className="text-gray-500 mt-1">Matricule: {user?.matricule}</p>
            </div>
            <Button onClick={() => router.push("/profile")}>Mon Profil</Button>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {dashboardData.active_session && (
          <Card className="mb-6 border-l-4 border-l-green-500">
            <CardContent className="py-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Session en cours</p>
                  <p className="text-lg font-semibold">
                    {dashboardData.active_session.evaluation.nom}
                  </p>
                  <p className="text-sm text-gray-600">
                    Durée: {dashboardData.active_session.duree_minutes} min
                  </p>
                </div>
                <Button
                  onClick={() =>
                    router.push(`/sessions/${dashboardData.active_session.id}`)
                  }
                >
                  Reprendre
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium text-gray-500 flex items-center gap-2">
                <BookOpen className="w-4 h-4" />
                Sessions terminées
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold">
                {stats.sessions.terminees}
              </div>
              <p className="text-xs text-gray-500 mt-1">
                {stats.sessions.taux_completion}% de complétion
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium text-gray-500 flex items-center gap-2">
                <TrendingUp className="w-4 h-4" />
                Score moyen
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div
                className={`text-3xl font-bold ${getScoreColor(stats.scores.moyenne)}`}
              >
                {stats.scores.moyenne}%
              </div>
              <p className="text-xs text-gray-500 mt-1">
                Meilleur: {stats.scores.meilleur}%
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium text-gray-500 flex items-center gap-2">
                <AlertCircle className="w-4 h-4" />
                Alertes
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold text-orange-600">
                {stats.fraudes.total_detectees}
              </div>
              <p className="text-xs text-gray-500 mt-1">
                {stats.fraudes.moyenne_par_session} par session
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium text-gray-500 flex items-center gap-2">
                <Clock className="w-4 h-4" />
                Concentration
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold text-blue-600">
                {stats.concentration.taux_moyen}%
              </div>
              <p className="text-xs text-gray-500 mt-1">Taux moyen</p>
            </CardContent>
          </Card>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Calendar className="w-5 h-5" />
                Évaluations à venir
              </CardTitle>
            </CardHeader>
            <CardContent>
              {dashboardData.upcoming_evaluations.count === 0 ? (
                <p className="text-gray-500 text-center py-8">
                  Aucune évaluation prévue
                </p>
              ) : (
                <div className="space-y-3">
                  {dashboardData.upcoming_evaluations.evaluations.map(
                    (evaluation: any) => (
                      <div
                        key={evaluation.id}
                        className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                      >
                        <div className="flex-1">
                          <p className="font-medium">{evaluation.nom}</p>
                          <p className="text-sm text-gray-500">
                            {formatDate(evaluation.date)}
                          </p>
                          <p className="text-xs text-gray-400">
                            Durée: {formatDuration(evaluation.duree)}
                          </p>
                        </div>
                        <div className="text-right">
                          <div className="text-sm font-semibold text-primary-600">
                            Dans {evaluation.jours_restants}j
                          </div>
                          <Button
                            size="sm"
                            onClick={() => handleStartSession(evaluation.id)}
                            className="mt-2"
                          >
                            <Play className="w-3 h-3 mr-1" />
                            Démarrer
                          </Button>
                        </div>
                      </div>
                    ),
                  )}
                </div>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Sessions récentes</CardTitle>
            </CardHeader>
            <CardContent>
              {dashboardData.recent_sessions.count === 0 ? (
                <p className="text-gray-500 text-center py-8">Aucune session</p>
              ) : (
                <div className="space-y-3">
                  {dashboardData.recent_sessions.sessions.map(
                    (session: any) => (
                      <div
                        key={session.id}
                        className="flex items-center justify-between p-3 bg-gray-50 rounded-lg cursor-pointer hover:bg-gray-100"
                        onClick={() => router.push(`/sessions/${session.id}`)}
                      >
                        <div className="flex-1">
                          <div className="flex items-center gap-2">
                            <span
                              className={`px-2 py-1 text-xs rounded-full ${
                                session.etat === "terminee"
                                  ? "bg-green-100 text-green-700"
                                  : session.etat === "active"
                                    ? "bg-blue-100 text-blue-700"
                                    : "bg-red-100 text-red-700"
                              }`}
                            >
                              {session.etat}
                            </span>
                          </div>
                          <p className="text-sm text-gray-500 mt-1">
                            {formatDate(session.debut)}
                          </p>
                          {session.duree_minutes && (
                            <p className="text-xs text-gray-400">
                              Durée: {formatDuration(session.duree_minutes)}
                            </p>
                          )}
                        </div>
                        {session.score !== null && (
                          <div
                            className={`text-2xl font-bold ${getScoreColor(session.score)}`}
                          >
                            {session.score}%
                          </div>
                        )}
                      </div>
                    ),
                  )}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
