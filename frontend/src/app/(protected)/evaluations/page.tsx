"use client";

// DÉPLACÉ dans route group (protected) avec fix apostrophes
import Button from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import api from "@/lib/api";
import { formatDate, formatDuration } from "@/lib/utils";
import { ArrowLeft, Calendar, Clock, Play } from "lucide-react";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";

export default function EvaluationsPage() {
  const router = useRouter();

  const [evaluations, setEvaluations] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  const fetchEvaluations = useCallback(async () => {
    try {
      const { data } = await api.get("/api/user/evaluations");
      setEvaluations(Array.isArray(data) ? data : data.evaluations || []);
    } catch (error) {
      toast.error("Erreur lors du chargement des évaluations");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchEvaluations();
  }, [fetchEvaluations]);

  const handleStartSession = (evaluationId: number) => {
    router.push(`/sessions/live?evaluation_id=${evaluationId}`);
  };

  const now = new Date();
  const upcomingEvaluations = evaluations.filter((e) => new Date(e.date) > now);
  const pastEvaluations = evaluations.filter((e) => new Date(e.date) <= now);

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

          <h1 className="text-3xl font-bold text-gray-900">Mes évaluations</h1>
          <p className="text-gray-500 mt-1">
            {evaluations.length} évaluation{evaluations.length > 1 ? "s" : ""}
          </p>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {upcomingEvaluations.length > 0 && (
          <div className="mb-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-4">
              À venir ({upcomingEvaluations.length})
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {upcomingEvaluations.map((evaluation) => {
                const evaluationDate = new Date(evaluation.date);
                const daysRemaining = Math.ceil(
                  (evaluationDate.getTime() - now.getTime()) /
                    (1000 * 60 * 60 * 24),
                );

                return (
                  <Card
                    key={evaluation.id}
                    className="border-l-4 border-l-green-500"
                  >
                    <CardHeader>
                      <CardTitle className="text-lg">
                        {evaluation.nom}
                      </CardTitle>
                      <div className="text-sm font-semibold text-green-600">
                        Dans {daysRemaining} jour{daysRemaining > 1 ? "s" : ""}
                      </div>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        <div className="flex items-center gap-2 text-sm text-gray-600">
                          <Calendar className="w-4 h-4" />
                          <span>{formatDate(evaluation.date)}</span>
                        </div>

                        <div className="flex items-center gap-2 text-sm text-gray-600">
                          <Clock className="w-4 h-4" />
                          <span>{formatDuration(evaluation.duree)}</span>
                        </div>

                        <div
                          className={`px-3 py-1 text-xs rounded-full font-semibold inline-block ${
                            evaluation.etat === "planifie"
                              ? "bg-green-100 text-green-700"
                              : "bg-red-100 text-red-700"
                          }`}
                        >
                          {evaluation.etat}
                        </div>

                        <Button
                          onClick={() => handleStartSession(evaluation.id)}
                          className="w-full mt-4"
                          size="sm"
                        >
                          <Play className="w-4 h-4 mr-2" />
                          Démarrer la session
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          </div>
        )}

        {pastEvaluations.length > 0 && (
          <div>
            <h2 className="text-2xl font-bold text-gray-900 mb-4">
              Passées ({pastEvaluations.length})
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {pastEvaluations.map((evaluation) => (
                <Card key={evaluation.id} className="opacity-75">
                  <CardHeader>
                    <CardTitle className="text-lg">{evaluation.nom}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="flex items-center gap-2 text-sm text-gray-600">
                        <Calendar className="w-4 h-4" />
                        <span>{formatDate(evaluation.date)}</span>
                      </div>

                      <div className="flex items-center gap-2 text-sm text-gray-600">
                        <Clock className="w-4 h-4" />
                        <span>{formatDuration(evaluation.duree)}</span>
                      </div>

                      <div className="px-3 py-1 text-xs rounded-full font-semibold inline-block bg-gray-100 text-gray-700">
                        Terminée
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        )}

        {evaluations.length === 0 && (
          <Card>
            <CardContent className="py-12 text-center">
              <Calendar className="w-12 h-12 mx-auto text-gray-400 mb-4" />
              <p className="text-gray-500">Aucune évaluation disponible</p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
