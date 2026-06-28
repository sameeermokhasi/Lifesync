import { Routes, Route, useLocation, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard, Activity, Users, MessageSquare,
  BarChart3, Brain, Settings, Power, Sparkles
} from 'lucide-react';
import { AnimatePresence } from 'framer-motion';
import { useWebSocket } from './hooks/useWebSocket';
import { useDashboardStore } from './store/dashboardStore';
import Dashboard from './pages/Dashboard';
import EventFeed from './pages/EventFeed';
import Customers from './pages/Customers';
import NudgeCenter from './pages/NudgeCenter';
import Analytics from './pages/Analytics';
import MLModels from './pages/MLModels';
import SettingsPage from './pages/Settings';
import LiveDemo from './pages/LiveDemo';
import SimulateModal from './components/SimulateModal';

const NAV_ITEMS = [
  { path: '/', label: 'Overview', icon: LayoutDashboard },
  { path: '/events', label: 'Live Feed', icon: Activity },
  { path: '/customers', label: 'Customers', icon: Users },
  { path: '/nudges', label: 'Campaigns', icon: MessageSquare },
  { path: '/analytics', label: 'Analytics', icon: BarChart3 },
  { path: '/models', label: 'ML Engine', icon: Brain },
  { path: '/demo', label: 'Live Demo', icon: Sparkles },
  { path: '/settings', label: 'Settings', icon: Settings },
];

export default function App() {
  const location = useLocation();
  const navigate = useNavigate();
  const { connected } = useWebSocket();
  const pipelineActive = useDashboardStore(s => s.pipelineActive);
  const simulateModalOpen = useDashboardStore(s => s.simulateModalOpen);
  const setSimulateModalOpen = useDashboardStore(s => s.setSimulateModalOpen);

  return (
    <div className="app-shell">
      {/* Top Navbar */}
      <header className="top-nav">
        <div className="nav-brand-section" onClick={() => navigate('/')}>
          <span style={{ fontSize: '24px', fontWeight: 800, letterSpacing: '-0.04em', color: '#ffffff' }}>
            LifeSync<span style={{ color: '#cbff00' }}>.</span>
          </span>
        </div>

        {/* Center navigation links */}
        <nav className="nav-links">
          {NAV_ITEMS.map(item => {
            const isActive = location.pathname === item.path;
            return (
              <button
                key={item.path}
                className={`nav-link-btn ${isActive ? 'active' : ''}`}
                onClick={() => navigate(item.path)}
              >
                {item.label}
              </button>
            );
          })}
        </nav>

        {/* Right side connection indicator & CTA */}
        <div className="nav-actions">
          <div className="live-indicator">
            <div className={`live-dot ${connected ? 'green' : 'red'}`} style={{ background: connected ? '#ffffff' : '#525252', boxShadow: connected ? '0 0 8px #ffffff' : 'none' }} />
            <span style={{ fontSize: '12px' }}>{connected ? 'Realtime' : 'Offline'}</span>
          </div>

          <div
            className="flex items-center gap-2"
            style={{
              background: 'rgba(255,255,255,0.03)',
              border: '1px solid var(--border)',
              padding: '6px 12px',
              borderRadius: 'var(--radius-sm)'
            }}
          >
            <Power size={13} style={{ color: pipelineActive ? '#ffffff' : '#525252' }} />
            <span className="mono" style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>
              {pipelineActive ? 'Active' : 'Paused'}
            </span>
          </div>

          <button className="btn btn-primary btn-sm" style={{ padding: '6px 14px', borderRadius: '8px' }} onClick={() => setSimulateModalOpen(true)}>
            Simulate Txn
          </button>
        </div>
      </header>

      {/* Main Content Area */}
      <div className="main-wrapper">
        <main className="page-content-container">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/events" element={<EventFeed />} />
            <Route path="/customers" element={<Customers />} />
            <Route path="/nudges" element={<NudgeCenter />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/models" element={<MLModels />} />
            <Route path="/demo" element={<LiveDemo />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Routes>
        </main>
      </div>

      {/* Global Simulate Modal Overlay */}
      <AnimatePresence>
        {simulateModalOpen && (
          <SimulateModal onClose={() => setSimulateModalOpen(false)} />
        )}
      </AnimatePresence>
    </div>
  );
}

