"use client";

// FIX: Wrap useSearchParams dans Suspense pour éviter l'erreur de build
import LiveMonitoring from "@/components/session/LiveMonitoring";
import Button from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import api from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { AlertCircle, ArrowLeft } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useRef, useState } from "react";
import { toast } from "sonner";

// CHANGEMENT: Composant séparé pour utiliser useSearchParams
function SessionLiveContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const evaluationId = searchParams?.get("evaluation_id");

  const { isAuthenticated } = useAuthStore();
  const [sessionId, setSessionId] = useState<number | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [evaluation, setEvaluation] = useState<any>(null);

  // FIX: Protection contre double appel (React Strict Mode)
  const hasStartedSession = useRef(false);

  useEffect(() => {
    if (!isAuthenticated) {
      router.push("/login");
      return;
    }

    if (!evaluationId) {
      toast.error("ID d&apos;évaluation manquant");
      router.push("/dashboard/student");
      return;
    }

    // FIX: Empêcher double appel avec useRef
    if (hasStartedSession.current) return;
    hasStartedSession.current = true;

    startSession();
  }, []); // Dépendances vides OK car on utilise useRef

  const startSession = async () => {
    try {
      const { data } = await api.post("/api/user/sessions/start", {
        evaluation_id: parseInt(evaluationId!),
      });

      if (data.success) {
        setSessionId(data.session.id);
        setEvaluation(data.evaluation);
        toast.success("Session démarrée avec succès");
      } else {
        toast.error(data.message);
        router.push("/dashboard/student");
      }
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail ||
          "Erreur lors du démarrage de la session",
      );
      router.push("/dashboard/student");
    } finally {
      setIsLoading(false);
    }
  };

  const handleEndSession = async () => {
    if (!sessionId) return;

    const confirm = window.confirm(
      "Êtes-vous sûr de vouloir terminer cette session ?",
    );
    if (!confirm) return;

    try {
      const { data } = await api.post(`/api/user/sessions/${sessionId}/end`);

      if (data.success) {
        toast.success("Session terminée avec succès");
        router.push(`/sessions/${sessionId}`);
      } else {
        toast.error(data.message);
      }
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail || "Erreur lors de la fin de session",
      );
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Démarrage de la session...</p>
        </div>
      </div>
    );
  }

  if (!sessionId) return null;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <Button
                variant="ghost"
                onClick={() => router.push("/dashboard/student")}
                className="mb-2"
              >
                <ArrowLeft className="w-4 h-4 mr-2" />
                Retour au dashboard
              </Button>
              <h1 className="text-3xl font-bold text-gray-900">
                {evaluation?.nom || "Session en cours"}
              </h1>
              <p className="text-gray-500 mt-1">Session ID: {sessionId}</p>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Instructions importantes */}
        <Card className="mb-6 border-l-4 border-l-yellow-500">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-yellow-700">
              <AlertCircle className="w-5 h-5" />
              Instructions importantes
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2 text-sm text-gray-700">
              <li className="flex items-start gap-2">
                <span className="text-yellow-600 font-bold">•</span>
                Gardez votre visage visible et bien éclairé en permanence
              </li>
              <li className="flex items-start gap-2">
                <span className="text-yellow-600 font-bold">•</span>
                Regardez l&apos;écran et évitez de détourner le regard
              </li>
              <li className="flex items-start gap-2">
                <span className="text-yellow-600 font-bold">•</span>
                Une vérification faciale automatique sera effectuée toutes les 5
                secondes
              </li>
              <li className="flex items-start gap-2">
                <span className="text-yellow-600 font-bold">•</span>
                Toute activité suspecte sera enregistrée et signalée
              </li>
            </ul>
          </CardContent>
        </Card>

        {/* Composant de surveillance */}
        <LiveMonitoring sessionId={sessionId} onEnd={handleEndSession} />
      </div>
    </div>
  );
}

// CHANGEMENT: Wrapper avec Suspense
export default function SessionLivePage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen flex items-center justify-center">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Chargement...</p>
          </div>
        </div>
      }
    >
      <SessionLiveContent />
    </Suspense>
  );
}
