"use client";

// FIX: Ajouter fetchSessionDetail dans les dépendances
import Button from "@/components/ui/Button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/Card";
import api from "@/lib/api";
import {
  formatDate,
  formatDuration,
  getScoreBgColor,
  getScoreColor,
} from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";
import {
  Activity,
  AlertTriangle,
  ArrowLeft,
  Eye,
  FileText,
} from "lucide-react";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";

export default function SessionDetailPage() {
  const router = useRouter();
  const params = useParams();
  const sessionId = params?.id;

  const { user } = useAuthStore();
  const [session, setSession] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  // FIX: useCallback pour éviter warning
  const fetchSessionDetail = useCallback(async () => {
    if (!sessionId) {
      toast.error("ID de session manquant");
      router.back();
      return;
    }

    try {
      const endpoint =
        user?.role === "ADMIN"
          ? `/api/admin/sessions/${sessionId}`
          : `/api/user/sessions/${sessionId}`;

      const { data } = await api.get(endpoint);
      setSession(data);
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail ||
          "Erreur lors du chargement de la session",
      );
      router.back();
    } finally {
      setIsLoading(false);
    }
  }, [sessionId, user?.role, router]);

  useEffect(() => {
    fetchSessionDetail();
  }, [fetchSessionDetail]); // CHANGEMENT: Ajout dépendance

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

  if (!session) return null;

  const score = session.score;
  const dureeMinutes = session.fin
    ? Math.round(
        (new Date(session.fin).getTime() - new Date(session.debut).getTime()) /
          60000,
      )
    : null;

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

          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Détails de la session
              </h1>
              <p className="text-gray-500 mt-1">Session #{sessionId}</p>
            </div>

            <div
              className={`px-4 py-2 rounded-lg ${
                session.etat === "terminee"
                  ? "bg-green-100 text-green-700"
                  : session.etat === "active"
                    ? "bg-blue-100 text-blue-700"
                    : "bg-red-100 text-red-700"
              }`}
            >
              <span className="font-semibold uppercase">{session.etat}</span>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Score principal (si session terminée) */}
        {score && (
          <Card className={`mb-6 ${getScoreBgColor(score.score_final)}`}>
            <CardContent className="py-6">
              <div className="text-center">
                <p className="text-sm text-gray-600 mb-2">Score final</p>
                <div
                  className={`text-6xl font-bold ${getScoreColor(score.score_final)}`}
                >
                  {Math.round(score.score_final)}%
                </div>
                {score.score_final < 50 && (
                  <p className="text-red-600 font-semibold mt-4">
                    ⚠️ Session suspecte - Score insuffisant
                  </p>
                )}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Informations générales */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Informations générales</CardTitle>
            </CardHeader>
            <CardContent>
              <dl className="space-y-3">
                <div>
                  <dt className="text-sm font-medium text-gray-500">
                    Étudiant
                  </dt>
                  <dd className="text-lg font-semibold">{session.user.nom}</dd>
                  <dd className="text-sm text-gray-600">
                    {session.user.matricule}
                  </dd>
                </div>

                {session.evaluation && (
                  <div>
                    <dt className="text-sm font-medium text-gray-500">
                      Évaluation
                    </dt>
                    <dd className="text-lg font-semibold">
                      {session.evaluation.nom}
                    </dd>
                  </div>
                )}

                <div>
                  <dt className="text-sm font-medium text-gray-500">Début</dt>
                  <dd className="text-base">{formatDate(session.debut)}</dd>
                </div>

                {session.fin && (
                  <>
                    <div>
                      <dt className="text-sm font-medium text-gray-500">Fin</dt>
                      <dd className="text-base">{formatDate(session.fin)}</dd>
                    </div>
                    <div>
                      <dt className="text-sm font-medium text-gray-500">
                        Durée
                      </dt>
                      <dd className="text-base">
                        {formatDuration(dureeMinutes!)}
                      </dd>
                    </div>
                  </>
                )}
              </dl>
            </CardContent>
          </Card>

          {/* Statistiques détaillées */}
          {score && (
            <Card>
              <CardHeader>
                <CardTitle className="text-lg flex items-center gap-2">
                  <Activity className="w-5 h-5" />
                  Statistiques détaillées
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div>
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm text-gray-600">
                        Score d&apos;attention
                      </span>
                      <span className="font-semibold">
                        {Math.round(score.score_attention * 100)}%
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-600 h-2 rounded-full"
                        style={{ width: `${score.score_attention * 100}%` }}
                      ></div>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="bg-gray-50 p-3 rounded">
                      <p className="text-xs text-gray-500">Frames analysées</p>
                      <p className="text-2xl font-bold">
                        {score.total_frames_analyzed}
                      </p>
                    </div>
                    <div className="bg-green-50 p-3 rounded">
                      <p className="text-xs text-gray-500">Frames concentré</p>
                      <p className="text-2xl font-bold text-green-600">
                        {score.frames_concentre}
                      </p>
                    </div>
                    <div className="bg-orange-50 p-3 rounded">
                      <p className="text-xs text-gray-500">Frames distrait</p>
                      <p className="text-2xl font-bold text-orange-600">
                        {score.frames_distrait}
                      </p>
                    </div>
                    <div className="bg-red-50 p-3 rounded">
                      <p className="text-xs text-gray-500">Fraudes détectées</p>
                      <p className="text-2xl font-bold text-red-600">
                        {score.nb_fraudes_detectees}
                      </p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        {/* Alertes par type */}
        {score && (
          <Card className="mb-6">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-orange-500" />
                Distribution des alertes
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center p-4 bg-yellow-50 rounded-lg">
                  <Eye className="w-6 h-6 mx-auto mb-2 text-yellow-600" />
                  <p className="text-2xl font-bold text-yellow-700">
                    {score.nb_alertes_regard}
                  </p>
                  <p className="text-xs text-gray-600">Regard détourné</p>
                </div>

                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <Activity className="w-6 h-6 mx-auto mb-2 text-purple-600" />
                  <p className="text-2xl font-bold text-purple-700">
                    {score.nb_alertes_yeux_fermes}
                  </p>
                  <p className="text-xs text-gray-600">Yeux fermés</p>
                </div>

                <div className="text-center p-4 bg-orange-50 rounded-lg">
                  <AlertTriangle className="w-6 h-6 mx-auto mb-2 text-orange-600" />
                  <p className="text-2xl font-bold text-orange-700">
                    {score.nb_alertes_multiple_faces}
                  </p>
                  <p className="text-xs text-gray-600">Multiple visages</p>
                </div>

                <div className="text-center p-4 bg-red-50 rounded-lg">
                  <AlertTriangle className="w-6 h-6 mx-auto mb-2 text-red-600" />
                  <p className="text-2xl font-bold text-red-700">
                    {score.nb_alertes_absence}
                  </p>
                  <p className="text-xs text-gray-600">Absence visage</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Journal des événements */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <FileText className="w-5 h-5" />
              Journal des événements ({session.logs.length})
            </CardTitle>
            <CardDescription>
              Chronologie détaillée de la session
            </CardDescription>
          </CardHeader>
          <CardContent>
            {session.logs.length === 0 ? (
              <p className="text-gray-500 text-center py-8">
                Aucun événement enregistré
              </p>
            ) : (
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {session.logs.map((log: any) => (
                  <div
                    key={log.id}
                    className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg"
                  >
                    <div
                      className={`w-2 h-2 mt-2 rounded-full flex-shrink-0 ${
                        log.type.includes("fraud") || log.type.includes("alert")
                          ? "bg-red-500"
                          : log.type.includes("face")
                            ? "bg-blue-500"
                            : "bg-gray-400"
                      }`}
                    ></div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <p className="text-sm font-medium text-gray-900">
                          {log.type}
                        </p>
                        <p className="text-xs text-gray-500">
                          {new Date(log.date).toLocaleTimeString("fr-FR")}
                        </p>
                      </div>
                      <p className="text-sm text-gray-600 mt-1">
                        {log.message}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
