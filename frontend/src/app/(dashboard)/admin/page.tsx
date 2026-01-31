"use client";

// Fichier trop long, je vais juste déplacer sans modification
// Le contenu est identique à admin_dashboard mais dans (dashboard)/admin/
import Navbar from "@/components/layout/Navbar";
import Button from "@/components/ui/Button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/Card";
import api from "@/lib/api";
import { formatDate, getScoreColor } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";
import {
  Activity,
  AlertTriangle,
  BookOpen,
  Calendar,
  Eye,
  Shield,
  TrendingUp,
  Users,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";

export default function AdminDashboard() {
  const router = useRouter();
  const { user } = useAuthStore();
  const [dashboardData, setDashboardData] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  const fetchDashboard = useCallback(async () => {
    try {
      const { data } = await api.get("/api/admin/dashboard");
      setDashboardData(data);
    } catch (error) {
      toast.error("Erreur lors du chargement du dashboard");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboard();
    const interval = setInterval(fetchDashboard, 30000);
    return () => clearInterval(interval);
  }, [fetchDashboard]);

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

  const {
    global_stats,
    active_sessions,
    upcoming_evaluations,
    fraud_detection,
    leaderboard,
  } = dashboardData;

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
                <Shield className="w-8 h-8 text-primary-600" />
                Dashboard Admin
              </h1>
              <p className="text-gray-500 mt-1">
                Vue d&apos;ensemble du système de surveillance
              </p>
            </div>
            <div className="flex gap-2">
              <Button onClick={() => router.push("/admin/users")}>
                Gérer les utilisateurs
              </Button>
              <Button
                onClick={() => router.push("/admin/evaluations")}
                variant="secondary"
              >
                Gérer les évaluations
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats globales */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium text-gray-500 flex items-center gap-2">
                <Users className="w-4 h-4" />
                Utilisateurs
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold">
                {global_stats.users.total}
              </div>
              <div className="text-sm text-gray-500 mt-2 space-y-1">
                <p>Étudiants: {global_stats.users.students}</p>
                <p>Admins: {global_stats.users.admins}</p>
                <p className="text-primary-600">
                  {global_stats.users.enrollment_rate}% avec visage enrôlé
                </p>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium text-gray-500 flex items-center gap-2">
                <BookOpen className="w-4 h-4" />
                Évaluations
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold">
                {global_stats.evaluations.total}
              </div>
              <div className="text-sm text-gray-500 mt-2 space-y-1">
                <p>Planifiées: {global_stats.evaluations.planifiees}</p>
                <p>Annulées: {global_stats.evaluations.annulees}</p>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium text-gray-500 flex items-center gap-2">
                <Activity className="w-4 h-4" />
                Sessions
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold">
                {global_stats.sessions.total}
              </div>
              <div className="text-sm text-gray-500 mt-2 space-y-1">
                <p className="text-green-600 font-semibold">
                  Actives: {global_stats.sessions.actives}
                </p>
                <p>Terminées: {global_stats.sessions.terminees}</p>
                <p className="text-red-600">
                  Interrompues: {global_stats.sessions.interrompues}
                </p>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium text-gray-500 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4" />
                Fraudes détectées
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold text-red-600">
                {fraud_detection.alertes_distribution.total_fraudes}
              </div>
              <div className="text-sm text-gray-500 mt-2 space-y-1">
                <p>Regard: {fraud_detection.alertes_distribution.regard}</p>
                <p>
                  Yeux fermés:{" "}
                  {fraud_detection.alertes_distribution.yeux_fermes}
                </p>
                <p>
                  Multiple visages:{" "}
                  {fraud_detection.alertes_distribution.multiple_faces}
                </p>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Sessions actives */}
        <Card className="mb-6">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle className="flex items-center gap-2">
                  <Eye className="w-5 h-5 text-green-600" />
                  Sessions actives ({active_sessions.count})
                </CardTitle>
                <CardDescription>Surveillance en temps réel</CardDescription>
              </div>
              <div className="flex items-center gap-2">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
                </span>
                <span className="text-sm text-green-600 font-semibold">
                  LIVE
                </span>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            {active_sessions.count === 0 ? (
              <p className="text-gray-500 text-center py-8">
                Aucune session active pour le moment
              </p>
            ) : (
              <div className="space-y-3">
                {active_sessions.sessions.map((session: any) => (
                  <div
                    key={session.id}
                    className="flex items-center justify-between p-4 bg-gradient-to-r from-green-50 to-blue-50 rounded-lg border border-green-200"
                  >
                    <div className="flex-1">
                      <div className="flex items-center gap-3">
                        <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                        <div>
                          <p className="font-semibold">{session.user.nom}</p>
                          <p className="text-sm text-gray-600">
                            Matricule: {session.user.matricule}
                          </p>
                        </div>
                      </div>
                      <div className="mt-2 text-sm text-gray-500">
                        <p>Début: {formatDate(session.debut)}</p>
                        <p>Durée: {session.duree_minutes} minutes</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <div
                        className={`text-lg font-bold ${
                          session.nb_alertes === 0
                            ? "text-green-600"
                            : session.nb_alertes < 5
                              ? "text-yellow-600"
                              : "text-red-600"
                        }`}
                      >
                        {session.nb_alertes} alertes
                      </div>
                      <Button
                        size="sm"
                        onClick={() =>
                          router.push(`/admin/sessions/${session.id}`)
                        }
                        className="mt-2"
                      >
                        Surveiller
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Évaluations à venir */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Calendar className="w-5 h-5" />
                Évaluations à venir ({upcoming_evaluations.count})
              </CardTitle>
            </CardHeader>
            <CardContent>
              {upcoming_evaluations.count === 0 ? (
                <p className="text-gray-500 text-center py-8">
                  Aucune évaluation prévue
                </p>
              ) : (
                <div className="space-y-3">
                  {upcoming_evaluations.evaluations.map((evaluation: any) => (
                    <div
                      key={evaluation.id}
                      className="p-3 bg-gray-50 rounded-lg"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex-1">
                          <p className="font-medium">{evaluation.nom}</p>
                          <p className="text-sm text-gray-500">
                            {formatDate(evaluation.date)}
                          </p>
                          <p className="text-xs text-gray-400 mt-1">
                            {evaluation.students_registered} étudiants inscrits
                          </p>
                        </div>
                        <div className="text-right">
                          <div className="text-sm font-semibold text-primary-600">
                            Dans {evaluation.jours_restants}j
                          </div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Sessions suspectes */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-red-600">
                <AlertTriangle className="w-5 h-5" />
                Sessions suspectes
              </CardTitle>
              <CardDescription>Scores inférieurs à 50%</CardDescription>
            </CardHeader>
            <CardContent>
              {fraud_detection.suspicious_sessions.length === 0 ? (
                <p className="text-gray-500 text-center py-8">
                  Aucune session suspecte
                </p>
              ) : (
                <div className="space-y-3">
                  {fraud_detection.suspicious_sessions
                    .slice(0, 5)
                    .map((session: any) => (
                      <div
                        key={session.id}
                        className="p-3 bg-red-50 rounded-lg border border-red-200 cursor-pointer hover:bg-red-100"
                        onClick={() =>
                          router.push(`/admin/sessions/${session.id}`)
                        }
                      >
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="font-medium text-red-900">
                              {session.user.nom}
                            </p>
                            <p className="text-sm text-red-700">
                              {session.nb_fraudes} fraudes détectées
                            </p>
                            <p className="text-xs text-gray-500">
                              {formatDate(session.date)}
                            </p>
                          </div>
                          <div className="text-2xl font-bold text-red-600">
                            {session.score}%
                          </div>
                        </div>
                      </div>
                    ))}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Top étudiants */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-green-600" />
                Top étudiants
              </CardTitle>
              <CardDescription>Meilleurs scores moyens</CardDescription>
            </CardHeader>
            <CardContent>
              {leaderboard.top_students.length === 0 ? (
                <p className="text-gray-500 text-center py-8">
                  Pas encore de données
                </p>
              ) : (
                <div className="space-y-3">
                  {leaderboard.top_students.map((student: any, idx: number) => (
                    <div
                      key={student.id}
                      className="flex items-center gap-3 p-3 bg-gradient-to-r from-green-50 to-blue-50 rounded-lg"
                    >
                      <div
                        className={`flex items-center justify-center w-8 h-8 rounded-full font-bold text-white ${
                          idx === 0
                            ? "bg-yellow-500"
                            : idx === 1
                              ? "bg-gray-400"
                              : idx === 2
                                ? "bg-orange-600"
                                : "bg-gray-300"
                        }`}
                      >
                        {idx + 1}
                      </div>
                      <div className="flex-1">
                        <p className="font-medium">{student.nom}</p>
                        <p className="text-xs text-gray-500">
                          {student.nb_sessions} sessions
                        </p>
                      </div>
                      <div
                        className={`text-xl font-bold ${getScoreColor(student.score_moyen)}`}
                      >
                        {student.score_moyen}%
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Pires performances */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-orange-600">
                <AlertTriangle className="w-5 h-5" />
                Étudiants à surveiller
              </CardTitle>
              <CardDescription>
                Plus grand nombre d&apos;alertes
              </CardDescription>
            </CardHeader>
            <CardContent>
              {leaderboard.worst_performers.length === 0 ? (
                <p className="text-gray-500 text-center py-8">
                  Pas encore de données
                </p>
              ) : (
                <div className="space-y-3">
                  {leaderboard.worst_performers.map((student: any) => (
                    <div
                      key={student.id}
                      className="p-3 bg-orange-50 rounded-lg border border-orange-200"
                    >
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="font-medium">{student.nom}</p>
                          <p className="text-sm text-gray-600">
                            Matricule: {student.matricule}
                          </p>
                        </div>
                        <div className="text-right">
                          <div className="text-lg font-bold text-red-600">
                            {student.total_fraudes}
                          </div>
                          <p className="text-xs text-gray-500">fraudes</p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
