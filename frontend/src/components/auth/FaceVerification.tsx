"use client";

// FIX: Ajouter toutes les dépendances dans useCallback
import Button from "@/components/ui/Button";
import { apiMultipart } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { Camera, X } from "lucide-react";
import { useCallback, useRef, useState } from "react";
import Webcam from "react-webcam";
import { toast } from "sonner";

interface FaceVerificationProps {
  onSuccess: (data: any) => void;
  onCancel: () => void;
}

export default function FaceVerification({
  onSuccess,
  onCancel,
}: FaceVerificationProps) {
  const webcamRef = useRef<Webcam>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isCameraReady, setIsCameraReady] = useState(false);
  const { partialToken } = useAuthStore();

  // FIX: Ajouter partialToken dans les dépendances
  const captureAndVerify = useCallback(async () => {
    if (!webcamRef.current) return;

    setIsLoading(true);

    try {
      const imageSrc = webcamRef.current.getScreenshot();
      if (!imageSrc) {
        toast.error("Impossible de capturer l&apos;image");
        return;
      }

      const blob = await fetch(imageSrc).then((r) => r.blob());
      const formData = new FormData();
      formData.append("image", blob, "face.jpg");

      // Ajouter le token partiel dans les headers
      const { data } = await apiMultipart.post(
        "/api/auth/face-verify",
        formData,
        {
          headers: {
            Authorization: `Bearer ${partialToken}`,
          },
        },
      );

      if (data.success) {
        onSuccess(data);
      } else {
        toast.error(data.message || "Vérification faciale échouée");
      }
    } catch (error: any) {
      toast.error(
        error.response?.data?.detail || "Erreur lors de la vérification",
      );
    } finally {
      setIsLoading(false);
    }
  }, [onSuccess, partialToken]); // CHANGEMENT: Ajout des dépendances

  return (
    <div className="space-y-4">
      <div className="relative rounded-lg overflow-hidden bg-gray-900">
        <Webcam
          ref={webcamRef}
          audio={false}
          screenshotFormat="image/jpeg"
          className="w-full"
          videoConstraints={{
            width: 640,
            height: 480,
            facingMode: "user",
          }}
          onUserMedia={() => setIsCameraReady(true)}
        />

        {!isCameraReady && (
          <div className="absolute inset-0 flex items-center justify-center bg-gray-900">
            <div className="text-white text-center">
              <Camera className="w-12 h-12 mx-auto mb-2 animate-pulse" />
              <p>Initialisation de la caméra...</p>
            </div>
          </div>
        )}
      </div>

      <div className="flex gap-2">
        <Button
          onClick={captureAndVerify}
          className="flex-1"
          disabled={!isCameraReady}
          isLoading={isLoading}
        >
          <Camera className="w-4 h-4 mr-2" />
          Vérifier mon visage
        </Button>
        <Button onClick={onCancel} variant="ghost" disabled={isLoading}>
          <X className="w-4 h-4" />
        </Button>
      </div>

      <p className="text-xs text-gray-500 text-center">
        Assurez-vous que votre visage est bien visible et éclairé
      </p>
    </div>
  );
}
