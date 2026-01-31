"use client";

// CORRECTION COMPLÈTE: Tous les liens utilisent les vraies URLs (sans route groups)
import Button from "@/components/ui/Button";
import { useAuthStore } from "@/store/authStore";
import {
  BookOpen,
  Calendar,
  FileText,
  LayoutDashboard,
  LogOut,
  User,
  Users,
} from "lucide-react";
import { useRouter } from "next/navigation";
import { toast } from "sonner";

export default function Navbar() {
  const router = useRouter();
  const { user, logout } = useAuthStore();

  const handleLogout = () => {
    logout();
    toast.success("Déconnexion réussie");
    router.push("/login");
  };

  const handleNavigation = (path: string) => {
    router.push(path);
  };

  if (!user) return null;

  return (
    <nav className="bg-white shadow-sm border-b">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo et titre */}
          <div className="flex items-center gap-4">
            <div className="flex-shrink-0">
              <h1 className="text-xl font-bold text-primary-600">
                📹 Online Monitoring
              </h1>
            </div>

            {/* Navigation */}
            <div className="hidden md:flex items-center gap-2">
              <Button
                variant="ghost"
                size="sm"
                onClick={() =>
                  handleNavigation(
                    user.role === "ADMIN" ? "/admin" : "/student",
                  )
                }
              >
                <LayoutDashboard className="w-4 h-4 mr-2" />
                Dashboard
              </Button>

              {user.role === "STUDENT" && (
                <>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleNavigation("/evaluations")}
                  >
                    <Calendar className="w-4 h-4 mr-2" />
                    Évaluations
                  </Button>

                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleNavigation("/sessions")}
                  >
                    <FileText className="w-4 h-4 mr-2" />
                    Sessions
                  </Button>
                </>
              )}

              {user.role === "ADMIN" && (
                <>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleNavigation("/admin/users")}
                  >
                    <Users className="w-4 h-4 mr-2" />
                    Utilisateurs
                  </Button>

                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleNavigation("/admin/evaluations")}
                  >
                    <BookOpen className="w-4 h-4 mr-2" />
                    Évaluations
                  </Button>
                </>
              )}
            </div>
          </div>

          {/* User menu */}
          <div className="flex items-center gap-3">
            {/* User info */}
            <div className="hidden sm:flex items-center gap-2 px-3 py-2 rounded-lg bg-gray-100">
              <User className="w-4 h-4 text-gray-600" />
              <div className="text-sm">
                <p className="font-semibold text-gray-900">{user.name}</p>
                <p className="text-xs text-gray-500">{user.matricule}</p>
              </div>
              <span
                className={`ml-2 px-2 py-1 text-xs rounded-full ${
                  user.role === "ADMIN"
                    ? "bg-purple-100 text-purple-700"
                    : "bg-blue-100 text-blue-700"
                }`}
              >
                {user.role}
              </span>
            </div>

            {/* Profile button */}
            {user.role === "STUDENT" && (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => handleNavigation("/profile")}
              >
                <User className="w-4 h-4" />
              </Button>
            )}

            {/* Logout button */}
            <Button variant="danger" size="sm" onClick={handleLogout}>
              <LogOut className="w-4 h-4 mr-2" />
              Déconnexion
            </Button>
          </div>
        </div>
      </div>
    </nav>
  );
}
