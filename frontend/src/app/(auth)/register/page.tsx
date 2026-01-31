"use client";

import Button from "@/components/ui/Button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/Card";
import { apiMultipart } from "@/lib/api";
import {
  AlertCircle,
  Camera,
  CheckCircle,
  Upload,
  UserPlus,
  X,
} from "lucide-react";
import Link from "next/link";
import { useCallback, useRef, useState } from "react";
import Webcam from "react-webcam";
import { toast } from "sonner";

export default function RegisterPage() {
  const [nom, setNom] = useState("");
  const [matricule, setMatricule] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isSuccess, setIsSuccess] = useState(false);

  // États pour la gestion des images
  const [captureMode, setCaptureMode] = useState<"file" | "webcam" | null>(
    null,
  );
  const [capturedImages, setCapturedImages] = useState<File[]>([]);
  const [previewUrls, setPreviewUrls] = useState<string[]>([]);
  const [isWebcamActive, setIsWebcamActive] = useState(false);

  const webcamRef = useRef<Webcam>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Démarrer la webcam
  const startWebcam = () => {
    setCaptureMode("webcam");
    setIsWebcamActive(true);
  };

  // Capturer une photo depuis la webcam
  const capturePhoto = useCallback(() => {
    if (webcamRef.current && capturedImages.length < 5) {
      const imageSrc = webcamRef.current.getScreenshot();
      if (!imageSrc) {
        toast.error("Impossible de capturer l'image");
        return;
      }

      fetch(imageSrc)
        .then((res) => res.blob())
        .then((blob) => {
          const file = new File([blob], `capture-${Date.now()}.jpg`, {
            type: "image/jpeg",
          });
          const url = URL.createObjectURL(blob);

          setCapturedImages((prev) => [...prev, file]);
          setPreviewUrls((prev) => [...prev, url]);

          toast.success(`Photo ${capturedImages.length + 1} capturée`);

          if (capturedImages.length + 1 >= 3) {
            toast.success("Vous pouvez maintenant vous inscrire !");
          }
        });
    } else if (capturedImages.length >= 5) {
      toast.warning("Maximum 5 photos autorisées");
    }
  }, [capturedImages.length]);

  // Gérer l'upload de fichiers
  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = Array.from(e.target.files || []);

    if (capturedImages.length + files.length > 5) {
      toast.error("Maximum 5 photos autorisées");
      return;
    }

    // Vérifier que ce sont des images
    const imageFiles = files.filter((file) => file.type.startsWith("image/"));
    if (imageFiles.length !== files.length) {
      toast.error("Seules les images sont acceptées");
      return;
    }

    const newUrls = imageFiles.map((file) => URL.createObjectURL(file));
    setCapturedImages((prev) => [...prev, ...imageFiles]);
    setPreviewUrls((prev) => [...prev, ...newUrls]);

    setCaptureMode("file");
    toast.success(`${imageFiles.length} photo(s) ajoutée(s)`);
  };

  // Supprimer une image
  const removeImage = (index: number) => {
    URL.revokeObjectURL(previewUrls[index]);
    setCapturedImages((prev) => prev.filter((_, i) => i !== index));
    setPreviewUrls((prev) => prev.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    // Validation côté client
    if (password !== confirmPassword) {
      toast.error("Les mots de passe ne correspondent pas");
      return;
    }

    if (password.length < 6) {
      toast.error("Le mot de passe doit contenir au moins 6 caractères");
      return;
    }

    // ✅ Validation des images (minimum 3)
    if (capturedImages.length < 3) {
      toast.error("Veuillez fournir au moins 3 photos de votre visage");
      return;
    }

    setIsLoading(true);

    try {
      // Arrêter la webcam si active
      setIsWebcamActive(false);

      // ✅ Création du FormData avec images
      const formData = new FormData();
      formData.append("nom", nom);
      formData.append("matricule", matricule);
      formData.append("password", password);

      // Ajouter toutes les images
      capturedImages.forEach((image) => {
        formData.append("images", image);
      });

      const { data } = await apiMultipart.post("/api/auth/register", formData);

      if (data.success || data.user?.id) {
        setIsSuccess(true);

        // Nettoyer les URLs de prévisualisation
        previewUrls.forEach((url) => URL.revokeObjectURL(url));

        toast.success(
          "Inscription réussie ! Votre compte doit être vérifié par un administrateur.",
          { duration: 6000 },
        );
      } else {
        toast.error(data.message || "Erreur lors de l'inscription");
      }
    } catch (error: any) {
      let errorMessage = "Erreur lors de l'inscription";

      if (error.response?.data?.detail) {
        const detail = error.response.data.detail;

        if (Array.isArray(detail)) {
          errorMessage = detail.map((err: any) => err.msg).join(", ");
        } else if (typeof detail === "string") {
          errorMessage = detail;
        } else if (typeof detail === "object") {
          errorMessage = detail.msg || JSON.stringify(detail);
        }
      }

      if (
        errorMessage.toLowerCase().includes("existe déjà") ||
        errorMessage.toLowerCase().includes("already exists") ||
        errorMessage.toLowerCase().includes("duplicate")
      ) {
        toast.error("Ce matricule est déjà utilisé");
      } else {
        toast.error(errorMessage);
      }
    } finally {
      setIsLoading(false);
    }
  };

  // ✅ Écran de succès après inscription
  if (isSuccess) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-50 to-primary-100 p-4">
        <Card className="w-full max-w-md">
          <CardHeader>
            <div className="flex justify-center mb-4">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center">
                <CheckCircle className="w-10 h-10 text-green-600" />
              </div>
            </div>
            <CardTitle className="text-center text-2xl">
              Inscription réussie !
            </CardTitle>
            <CardDescription className="text-center">
              Votre compte a été créé avec succès
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <p className="text-sm text-blue-800 text-center">
                <strong>Important :</strong> Votre compte doit être vérifié par
                un administrateur avant de pouvoir vous connecter.
              </p>
              <p className="text-sm text-blue-700 text-center mt-2">
                Vous recevrez une notification une fois votre compte validé.
              </p>
            </div>

            <div className="bg-gray-50 rounded-lg p-4 space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Nom :</span>
                <span className="font-medium text-gray-900">{nom}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Matricule :</span>
                <span className="font-medium text-gray-900">{matricule}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Photos fournies :</span>
                <span className="font-medium text-gray-900">
                  {capturedImages.length}
                </span>
              </div>
            </div>

            <Link href="/login" className="block">
              <Button className="w-full">Retour à la connexion</Button>
            </Link>
          </CardContent>
        </Card>
      </div>
    );
  }

  // ✅ Formulaire d'inscription
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-50 to-primary-100 p-4 py-8">
      <Card className="w-full max-w-2xl">
        <CardHeader>
          <CardTitle className="text-center flex items-center justify-center gap-2">
            <UserPlus className="w-6 h-6" />
            Créer un compte
          </CardTitle>
          <CardDescription className="text-center">
            Inscrivez-vous pour accéder à la plateforme
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Informations personnelles */}
            <div className="space-y-4">
              <h3 className="text-lg font-semibold text-gray-900">
                Informations personnelles
              </h3>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Nom complet
                </label>
                <input
                  type="text"
                  value={nom}
                  onChange={(e) => setNom(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  placeholder="Prénom Nom"
                  required
                  minLength={2}
                  disabled={isLoading}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Matricule
                </label>
                <input
                  type="text"
                  value={matricule}
                  onChange={(e) => setMatricule(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  placeholder="Votre matricule étudiant"
                  required
                  minLength={3}
                  disabled={isLoading}
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Mot de passe
                </label>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  placeholder="••••••••"
                  required
                  minLength={6}
                  disabled={isLoading}
                />
                <p className="text-xs text-gray-500 mt-1">
                  Minimum 6 caractères
                </p>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Confirmer le mot de passe
                </label>
                <input
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  placeholder="••••••••"
                  required
                  minLength={6}
                  disabled={isLoading}
                />
              </div>
            </div>

            {/* Section reconnaissance faciale */}
            <div className="space-y-4 border-t pt-6">
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  Reconnaissance faciale (obligatoire)
                </h3>
                <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 mb-4">
                  <div className="flex gap-2">
                    <AlertCircle className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
                    <div className="text-sm text-amber-800">
                      <p className="font-medium mb-1">
                        Instructions importantes :
                      </p>
                      <ul className="list-disc list-inside space-y-1">
                        <li>
                          Fournissez <strong>au moins 3 photos</strong> nettes
                          de votre visage
                        </li>
                        <li>
                          Assurez-vous d&apos;avoir un{" "}
                          <strong>bon éclairage</strong>
                        </li>
                        <li>Regardez directement la caméra</li>
                        <li>
                          Variez légèrement les angles (face, légèrement de
                          côté)
                        </li>
                        <li>Pas de lunettes de soleil, chapeau ou masque</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>

              {/* Choix du mode de capture */}
              {!captureMode && (
                <div className="grid grid-cols-2 gap-4">
                  <button
                    type="button"
                    onClick={startWebcam}
                    className="flex flex-col items-center justify-center p-6 border-2 border-dashed border-gray-300 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors"
                    disabled={isLoading}
                  >
                    <Camera className="w-8 h-8 text-gray-400 mb-2" />
                    <span className="text-sm font-medium text-gray-700">
                      Utiliser la webcam
                    </span>
                  </button>

                  <button
                    type="button"
                    onClick={() => {
                      setCaptureMode("file");
                      fileInputRef.current?.click();
                    }}
                    className="flex flex-col items-center justify-center p-6 border-2 border-dashed border-gray-300 rounded-lg hover:border-primary-500 hover:bg-primary-50 transition-colors"
                    disabled={isLoading}
                  >
                    <Upload className="w-8 h-8 text-gray-400 mb-2" />
                    <span className="text-sm font-medium text-gray-700">
                      Importer des photos
                    </span>
                  </button>
                </div>
              )}

              {/* Input caché pour les fichiers */}
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                multiple
                onChange={handleFileUpload}
                className="hidden"
              />

              {/* Webcam active */}
              {isWebcamActive && (
                <div className="space-y-3">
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
                    />
                  </div>
                  <div className="flex gap-2">
                    <Button
                      type="button"
                      onClick={capturePhoto}
                      className="flex-1"
                      disabled={capturedImages.length >= 5}
                    >
                      <Camera className="w-4 h-4 mr-2" />
                      Capturer ({capturedImages.length}/5)
                    </Button>
                    <Button
                      type="button"
                      onClick={() => {
                        setIsWebcamActive(false);
                        setCaptureMode(null);
                      }}
                      variant="secondary"
                    >
                      Arrêter
                    </Button>
                  </div>
                </div>
              )}

              {/* Prévisualisation des images */}
              {previewUrls.length > 0 && (
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <p className="text-sm font-medium text-gray-700">
                      Photos capturées ({capturedImages.length}/5)
                    </p>
                    {capturedImages.length < 3 && (
                      <p className="text-xs text-red-600">
                        Minimum 3 photos requises
                      </p>
                    )}
                  </div>
                  <div className="grid grid-cols-3 gap-3">
                    {previewUrls.map((url, index) => (
                      <div key={index} className="relative group">
                        <img
                          src={url}
                          alt={`Capture ${index + 1}`}
                          className="w-full h-32 object-cover rounded-lg border-2 border-gray-200"
                        />
                        <button
                          type="button"
                          onClick={() => removeImage(index)}
                          className="absolute top-1 right-1 p-1 bg-red-500 text-white rounded-full opacity-0 group-hover:opacity-100 transition-opacity"
                        >
                          <X className="w-4 h-4" />
                        </button>
                      </div>
                    ))}
                  </div>

                  {/* Bouton pour ajouter plus de photos */}
                  {capturedImages.length < 5 && (
                    <div className="mt-3 flex gap-2">
                      {captureMode === "webcam" && !isWebcamActive && (
                        <Button
                          type="button"
                          onClick={startWebcam}
                          variant="secondary"
                          className="flex-1"
                        >
                          <Camera className="w-4 h-4 mr-2" />
                          Reprendre la webcam
                        </Button>
                      )}
                      {captureMode === "file" && (
                        <Button
                          type="button"
                          onClick={() => fileInputRef.current?.click()}
                          variant="secondary"
                          className="flex-1"
                        >
                          <Upload className="w-4 h-4 mr-2" />
                          Ajouter des photos
                        </Button>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>

            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
              <p className="text-xs text-yellow-800">
                ⚠️ Après inscription, un administrateur devra vérifier votre
                compte avant que vous puissiez vous connecter.
              </p>
            </div>

            <Button
              type="submit"
              className="w-full"
              isLoading={isLoading}
              disabled={capturedImages.length < 3}
            >
              <UserPlus className="w-4 h-4 mr-2" />
              S&apos;inscrire
            </Button>

            <div className="text-center">
              <p className="text-sm text-gray-600">
                Vous avez déjà un compte ?{" "}
                <Link
                  href="/login"
                  className="text-primary-600 hover:text-primary-700 font-medium"
                >
                  Se connecter
                </Link>
              </p>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
