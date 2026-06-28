import { create } from 'zustand';
import { LifeEvent, Nudge, AnalyticsOverview } from '../types';

interface DashboardStore {
  events: LifeEvent[];
  recentNudges: Nudge[];
  overview: AnalyticsOverview | null;
  pipelineActive: boolean;
  wsConnected: boolean;
  simulateModalOpen: boolean;
  addEvent: (event: LifeEvent) => void;
  addNudge: (nudge: Nudge) => void;
  setOverview: (overview: AnalyticsOverview) => void;
  setPipelineActive: (active: boolean) => void;
  setWsConnected: (connected: boolean) => void;
  updateNudgeStatus: (nudgeId: string, status: string) => void;
  setSimulateModalOpen: (open: boolean) => void;
}

export const useDashboardStore = create<DashboardStore>((set) => ({
  events: [],
  recentNudges: [],
  overview: null,
  pipelineActive: true,
  wsConnected: false,
  simulateModalOpen: false,

  addEvent: (event) =>
    set((state) => ({
      events: [event, ...state.events].slice(0, 50),
    })),

  addNudge: (nudge) =>
    set((state) => ({
      recentNudges: [nudge, ...state.recentNudges].slice(0, 50),
    })),

  setOverview: (overview) => set({ overview }),

  setPipelineActive: (active) => set({ pipelineActive: active }),

  setWsConnected: (connected) => set({ wsConnected: connected }),

  updateNudgeStatus: (nudgeId, status) =>
    set((state) => ({
      recentNudges: state.recentNudges.map((n) =>
          n.id === nudgeId ? { ...n, status: status as any } : n
      ),
    })),

  setSimulateModalOpen: (open) => set({ simulateModalOpen: open }),
}));
