import { User } from "@/types/auth";
import { create } from "zustand";
import { persist } from "zustand/middleware";

interface AuthState {
  user: User | null;
  partialToken: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;

  setUser: (user: User | null) => void;
  setPartialToken: (token: string | null) => void;
  setTokens: (accessToken: string, refreshToken: string) => void;
  logout: () => void;
  checkAuth: () => Promise<void>;
  initialize: () => Promise<void>;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      partialToken: null,
      isAuthenticated: false,
      isLoading: true,

      setUser: (user) => {
        console.log("✅ setUser appelé:", user);
        set({ user, isAuthenticated: !!user, isLoading: false });
      },

      setPartialToken: (token) => {
        console.log(
          "✅ setPartialToken appelé:",
          token ? "token présent" : "null",
        );
        set({ partialToken: token });
      },

      setTokens: (accessToken, refreshToken) => {
        console.log("✅ setTokens appelé - stockage des tokens");
        localStorage.setItem("access_token", accessToken);
        localStorage.setItem("refresh_token", refreshToken);
        set({ isAuthenticated: true });
      },

      logout: () => {
        console.log("🚪 Logout - nettoyage");
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        set({ user: null, partialToken: null, isAuthenticated: false });
      },

      checkAuth: async () => {
        console.log("🔍 checkAuth - début");
        const token = localStorage.getItem("access_token");

        if (!token) {
          console.log("❌ Pas de token trouvé");
          set({ isLoading: false, isAuthenticated: false, user: null });
          return;
        }

        console.log("✅ Token trouvé, vérification...");
        try {
          const { api } = await import("@/lib/api");
          const { data } = await api.get("/api/auth/me");
          console.log("✅ Utilisateur vérifié:", data);

          // ✅ NOUVEAU : Récupération de is_verified depuis /api/auth/me
          // Le backend retourne maintenant : { id, nom, matricule, role, is_verified, ... }
          set({
            user: data,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error) {
          console.log("❌ Erreur de vérification, nettoyage des tokens");
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
          set({
            user: null,
            isAuthenticated: false,
            isLoading: false,
          });
        }
      },

      initialize: async () => {
        console.log("🚀 Initialize store");
        set({ isLoading: true });
        await get().checkAuth();
      },
    }),
    {
      name: "auth-storage",
      partialize: (state) => ({
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    },
  ),
);
