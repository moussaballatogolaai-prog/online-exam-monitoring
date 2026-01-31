"use client";

import { useAuthStore } from "@/store/authStore";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

interface ProtectedLayoutProps {
  children: React.ReactNode;
  requireRole?: "ADMIN" | "STUDENT";
}

export default function ProtectedLayout({
  children,
  requireRole,
}: ProtectedLayoutProps) {
  const router = useRouter();
  const { isAuthenticated, user, isLoading, initialize } = useAuthStore();
  const [mounted, setMounted] = useState(false);

  // Initialiser au montage
  useEffect(() => {
    setMounted(true);
    initialize();
  }, [initialize]);

  // Vérifier l'accès quand l'état change
  useEffect(() => {
    if (!mounted || isLoading) return;

    console.log("🔒 ProtectedLayout - vérification", {
      isAuthenticated,
      role: user?.role,
      requireRole,
    });

    if (!isAuthenticated) {
      console.log("❌ Non authentifié -> /login");
      router.push("/login");
      return;
    }

    if (requireRole && user?.role !== requireRole) {
      console.log("❌ Rôle incorrect:", user?.role, "!==", requireRole);
      const redirectPath = user?.role === "ADMIN" ? "/admin" : "/student";
      router.push(redirectPath);
      return;
    }

    console.log("✅ Accès autorisé");
  }, [mounted, isLoading, isAuthenticated, user, requireRole, router]);

  // Afficher loader pendant vérification
  if (!mounted || isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Vérification...</p>
        </div>
      </div>
    );
  }

  // Ne rien afficher si pas autorisé (en cours de redirection)
  if (!isAuthenticated || (requireRole && user?.role !== requireRole)) {
    return null;
  }

  return <>{children}</>;
}
