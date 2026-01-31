"use client";

import FaceVerification from "@/components/auth/FaceVerification";
import Button from "@/components/ui/Button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/Card";
import api from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { toast } from "sonner";

export default function LoginPage() {
  const router = useRouter();
  const { setPartialToken, setUser, setTokens } = useAuthStore();

  const [step, setStep] = useState<1 | 2>(1);
  const [matricule, setMatricule] = useState("");
  const [password, setPassword] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleStep1 = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const { data } = await api.post("/api/auth/login", {
        matricule,
        password,
      });

      if (data.success) {
        setPartialToken(data.partial_token);
        setStep(2);
        toast.success(
          "Authentification réussie. Veuillez vérifier votre visage.",
        );
      } else {
        toast.error(data.message || "Échec de connexion");
      }
    } catch (error: any) {
      // ✅ NOUVEAU : Interception de l'erreur de vérification admin
      // Le backend retourne : "Vous n'êtes pas encore vérifié par un administrateur"
      const errorMessage =
        error.response?.data?.detail || "Erreur de connexion";

      // Détection de l'erreur spécifique de non-vérification
      if (
        errorMessage.includes("pas encore vérifié") ||
        errorMessage.includes("not verified")
      ) {
        toast.error(
          "Votre compte doit être vérifié par un administrateur avant de pouvoir vous connecter.",
          { duration: 5000 },
        );
      } else {
        toast.error(errorMessage);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleFaceVerificationSuccess = async (data: any) => {
    console.log("🎉 Face verification success:", data);

    setTokens(data.access_token, data.refresh_token);
    setUser(data.user);

    toast.success("Connexion réussie !");

    await new Promise((resolve) => setTimeout(resolve, 100));

    console.log("🔄 Redirection vers dashboard, rôle:", data.user.role);
    if (data.user.role === "ADMIN") {
      router.push("/admin");
    } else {
      router.push("/student");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-50 to-primary-100 p-4">
      <Card className="w-full max-w-md">
        <CardHeader>
          <CardTitle className="text-center">
            {step === 1 ? "Connexion" : "Vérification Faciale"}
          </CardTitle>
          <CardDescription className="text-center">
            {step === 1
              ? "Entrez vos identifiants pour continuer"
              : "Positionnez votre visage devant la caméra"}
          </CardDescription>
        </CardHeader>
        <CardContent>
          {step === 1 ? (
            <form onSubmit={handleStep1} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Matricule
                </label>
                <input
                  type="text"
                  value={matricule}
                  onChange={(e) => setMatricule(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  placeholder="Votre matricule"
                  required
                  minLength={3}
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
                />
              </div>

              <Button type="submit" className="w-full" isLoading={isLoading}>
                Continuer
              </Button>

              {/* ✅ NOUVEAU : Lien vers inscription */}
              <div className="text-center mt-4">
                <p className="text-sm text-gray-600">
                  Vous n&apos;avez pas de compte ?{" "}
                  <Link
                    href="/register"
                    className="text-primary-600 hover:text-primary-700 font-medium"
                  >
                    S&apos;inscrire
                  </Link>
                </p>
              </div>
            </form>
          ) : (
            <FaceVerification
              onSuccess={handleFaceVerificationSuccess}
              onCancel={() => {
                setStep(1);
                setPartialToken(null);
              }}
            />
          )}
        </CardContent>
      </Card>
    </div>
  );
}
