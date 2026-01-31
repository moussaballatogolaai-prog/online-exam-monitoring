"use client";

import Button from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { apiMultipart } from "@/lib/api";
import { FrameAnalysisResult } from "@/types/session";
import { AlertTriangle, Camera, Eye, StopCircle } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import Webcam from "react-webcam";
import { toast } from "sonner";

interface LiveMonitoringProps {
  sessionId: number;
  onEnd: () => void;
}

export default function LiveMonitoring({
  sessionId,
  onEnd,
}: LiveMonitoringProps) {
  const webcamRef = useRef<Webcam>(null);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  const [isActive, setIsActive] = useState(false);
  const [frameNumber, setFrameNumber] = useState(0);
  const [stats, setStats] = useState({
    attention_score: 100,
    total_alerts: 0,
    total_frames: 0,
  });
  const [recentAlerts, setRecentAlerts] = useState<string[]>([]);
  const [lastVerification, setLastVerification] = useState<any>(null);

  const analyzeFrame = useCallback(async () => {
    if (!webcamRef.current || !isActive) return;

    try {
      const imageSrc = webcamRef.current.getScreenshot();
      if (!imageSrc) return;

      const blob = await fetch(imageSrc).then((r) => r.blob());
      const formData = new FormData();
      formData.append("frame", blob, "frame.jpg");

      const { data } = await apiMultipart.post<FrameAnalysisResult>(
        `/api/user/sessions/${sessionId}/analyze-frame?frame_number=${frameNumber}`,
        formData,
      );

      if (data.success) {
        setStats({
          attention_score: data.session_stats.score_attention,
          total_alerts: data.session_stats.nb_alertes,
          total_frames: data.session_stats.total_frames,
        });

        if (data.alerts.length > 0) {
          setRecentAlerts((prev) => [...data.alerts, ...prev].slice(0, 5));
        }

        // Vérification faciale toutes les 150 frames
        if (data.face_verification) {
          setLastVerification(data.face_verification);

          if (!data.face_verification.verified) {
            toast.error("⚠️ Personne différente détectée !", {
              duration: 5000,
            });
          }
        }

        // Alerte critique
        if (data.critical_alert) {
          toast.error(data.alert_message, { duration: 5000 });
        }
      }

      setFrameNumber((prev) => prev + 1);
    } catch (error: any) {
      console.error("Erreur analyse frame:", error);
    }
  }, [sessionId, frameNumber, isActive]);

  useEffect(() => {
    if (isActive) {
      // Analyser toutes les secondes (ajustable selon les besoins)
      intervalRef.current = setInterval(analyzeFrame, 1000);
    } else {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    }

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [isActive, analyzeFrame]);

  const handleStart = () => {
    setIsActive(true);
    toast.success("Surveillance démarrée");
  };

  const handleStop = () => {
    setIsActive(false);
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }
    toast.info("Surveillance en pause");
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      {/* Zone vidéo */}
      <div className="lg:col-span-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Camera className="w-5 h-5" />
                Surveillance en direct
              </span>
              {isActive && (
                <span className="flex items-center gap-2 text-sm text-green-600">
                  <span className="relative flex h-3 w-3">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                    <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
                  </span>
                  En cours
                </span>
              )}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="relative rounded-lg overflow-hidden bg-gray-900 mb-4">
              <Webcam
                ref={webcamRef}
                audio={false}
                screenshotFormat="image/jpeg"
                className="w-full"
                videoConstraints={{
                  width: 1280,
                  height: 720,
                  facingMode: "user",
                }}
              />
            </div>

            <div className="flex gap-2">
              {!isActive ? (
                <Button onClick={handleStart} className="flex-1">
                  <Camera className="w-4 h-4 mr-2" />
                  Démarrer la surveillance
                </Button>
              ) : (
                <Button
                  onClick={handleStop}
                  variant="secondary"
                  className="flex-1"
                >
                  <StopCircle className="w-4 h-4 mr-2" />
                  Pause
                </Button>
              )}

              <Button onClick={onEnd} variant="danger">
                Terminer la session
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Statistiques en direct */}
      <div className="space-y-4">
        {/* Score d'attention */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Score d&apos;attention</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-center">
              <div
                className={`text-5xl font-bold mb-2 ${
                  stats.attention_score >= 80
                    ? "text-green-600"
                    : stats.attention_score >= 60
                      ? "text-yellow-600"
                      : "text-red-600"
                }`}
              >
                {Math.round(stats.attention_score * 100)}%
              </div>
              <p className="text-sm text-gray-500">
                {stats.total_frames} frames analysées
              </p>
            </div>
          </CardContent>
        </Card>

        {/* Alertes récentes */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-orange-500" />
              Alertes ({stats.total_alerts})
            </CardTitle>
          </CardHeader>
          <CardContent>
            {recentAlerts.length === 0 ? (
              <p className="text-sm text-gray-500 text-center py-4">
                Aucune alerte pour le moment
              </p>
            ) : (
              <ul className="space-y-2">
                {recentAlerts.map((alert, idx) => (
                  <li
                    key={idx}
                    className="text-sm bg-orange-50 text-orange-700 px-3 py-2 rounded"
                  >
                    {alert}
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>

        {/* Dernière vérification faciale */}
        {lastVerification && (
          <Card>
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <Eye className="w-4 h-4" />
                Vérification faciale
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div
                className={`text-center p-4 rounded-lg ${
                  lastVerification.verified
                    ? "bg-green-50 text-green-700"
                    : "bg-red-50 text-red-700"
                }`}
              >
                <p className="font-semibold">
                  {lastVerification.verified ? "✓ Vérifié" : "✗ Échec"}
                </p>
                <p className="text-sm mt-1">
                  Confiance: {Math.round(lastVerification.confidence * 100)}%
                </p>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
