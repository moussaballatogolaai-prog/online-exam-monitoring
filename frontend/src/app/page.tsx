"use client";

import { useAuthStore } from "@/store/authStore";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

export default function HomePage() {
  const router = useRouter();
  const { isAuthenticated, user, isLoading, initialize } = useAuthStore();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (!mounted) return;

    const checkAndRedirect = async () => {
      console.log("🏠 HomePage - début vérification");
      console.log("isLoading:", isLoading);
      console.log("isAuthenticated:", isAuthenticated);
      console.log("user:", user);

      // Initialiser le store si nécessaire
      await initialize();

      // Attendre que le loading soit fini
      if (isLoading) {
        console.log("⏳ Encore en chargement...");
        return;
      }

      console.log("✅ Chargement terminé, redirection...");

      if (isAuthenticated && user) {
        console.log("👤 Utilisateur authentifié, rôle:", user.role);
        if (user.role === "ADMIN") {
          console.log("➡️ Redirection vers admin");
          router.push("/admin");
        } else {
          console.log("➡️ Redirection vers student");
          router.push("/student");
        }
      } else {
        console.log("➡️ Pas authentifié, redirection vers /login");
        router.push("/login");
      }
    };

    checkAndRedirect();
  }, [mounted, isAuthenticated, user, isLoading, router, initialize]);

  return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
        <p className="mt-4 text-gray-600">
          Vérification de l&apos;authentification...
        </p>
      </div>
    </div>
  );
}
