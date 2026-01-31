import { create } from "zustand";

interface SessionState {
  activeSessionId: number | null;
  isMonitoring: boolean;
  frameCount: number;
  alerts: string[];
  attentionScore: number;

  setActiveSession: (id: number | null) => void;
  startMonitoring: () => void;
  stopMonitoring: () => void;
  incrementFrameCount: () => void;
  addAlert: (alert: string) => void;
  updateAttentionScore: (score: number) => void;
  reset: () => void;
}

export const useSessionStore = create<SessionState>((set) => ({
  activeSessionId: null,
  isMonitoring: false,
  frameCount: 0,
  alerts: [],
  attentionScore: 100,

  setActiveSession: (id) => set({ activeSessionId: id }),

  startMonitoring: () => set({ isMonitoring: true }),

  stopMonitoring: () => set({ isMonitoring: false }),

  incrementFrameCount: () =>
    set((state) => ({ frameCount: state.frameCount + 1 })),

  addAlert: (alert) =>
    set((state) => ({
      alerts: [alert, ...state.alerts].slice(0, 10), // Garder les 10 dernières alertes
    })),

  updateAttentionScore: (score) => set({ attentionScore: score }),

  reset: () =>
    set({
      activeSessionId: null,
      isMonitoring: false,
      frameCount: 0,
      alerts: [],
      attentionScore: 100,
    }),
}));
