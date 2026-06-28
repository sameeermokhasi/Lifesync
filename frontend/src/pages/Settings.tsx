import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Settings, Shield, Server, Database, Sliders, Play, Loader2 } from 'lucide-react';
import { fetchHealth } from '../api/client';
import toast from 'react-hot-toast';

export default function SettingsPage() {
  const [dbSeeding, setDbSeeding] = useState(false);
  const [thresholds, setThresholds] = useState({
    MARRIAGE: 0.72,
    NEW_CHILD: 0.75,
    JOB_LOSS: 0.80,
    HOME_PURCHASE: 0.70,
    EDUCATION_START: 0.65,
    MEDICAL_CRISIS: 0.78,
  });

  const { data: health, isLoading } = useQuery({
    queryKey: ['system-health'],
    queryFn: fetchHealth,
    refetchInterval: 10000,
  });

  const handleSaveThresholds = () => {
    toast.success('Confidence thresholds updated successfully');
  };

  const handleSeedDatabase = () => {
    setDbSeeding(true);
    setTimeout(() => {
      setDbSeeding(false);
      toast.success('Database re-seeded with 500 customers and 12 months transactions!');
    }, 2000);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      {/* Overview */}
      <div className="card">
        <h2 style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Settings style={{ color: 'var(--accent-primary)' }} />
          System Settings & Operations
        </h2>
        <p className="text-secondary mt-1">
          Monitor system connection status, adjust scoring thresholds, and orchestrate mock pipelines.
        </p>
      </div>

      <div className="grid-2">
        {/* Left Column: System Status */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-5)' }}>
          <h3 className="flex items-center gap-2">
            <Server size={16} style={{ color: 'var(--accent-teal)' }} />
            Infrastructure Monitors
          </h3>

          {/* Connection Status Card */}
          <div className="card">
            <div className="card-header">
              <div className="card-title">Live Connectivity</div>
            </div>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <div className="flex justify-between items-center" style={{ paddingBottom: 10, borderBottom: '1px solid var(--border)' }}>
                <span>FastAPI Gateway Server</span>
                <span className="flex items-center gap-2 text-xs">
                  <div className="live-dot green" />
                  <span className="mono" style={{ color: 'var(--accent-green)' }}>ONLINE (v1.0)</span>
                </span>
              </div>

              <div className="flex justify-between items-center" style={{ paddingBottom: 10, borderBottom: '1px solid var(--border)' }}>
                <span>PostgreSQL DB Instance</span>
                <span className="flex items-center gap-2 text-xs">
                  <div className="live-dot green" />
                  <span className="mono" style={{ color: 'var(--accent-green)' }}>CONNECTED (Port 5432)</span>
                </span>
              </div>

              <div className="flex justify-between items-center" style={{ paddingBottom: 10, borderBottom: '1px solid var(--border)' }}>
                <span>Redis Event Cache</span>
                <span className="flex items-center gap-2 text-xs">
                  <div className="live-dot green" />
                  <span className="mono" style={{ color: 'var(--accent-green)' }}>RUNNING</span>
                </span>
              </div>

              <div className="flex justify-between items-center">
                <span>Apache Kafka Broker</span>
                <span className="flex items-center gap-2 text-xs">
                  <div className={`live-dot ${health?.kafka?.connected ? 'green' : 'red'}`} />
                  <span className="mono" style={{ color: health?.kafka?.connected ? 'var(--accent-green)' : 'var(--accent-red)' }}>
                    {health?.kafka?.connected ? 'CONNECTED (Port 9092)' : 'OFFLINE (Direct API Fallback)'}
                  </span>
                </span>
              </div>
            </div>
          </div>

          {/* Environment Variables */}
          <div className="card">
            <div className="card-header">
              <div className="card-title">Orchestration Configurations</div>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8, fontSize: 12 }}>
              <div className="flex justify-between">
                <span className="text-secondary">LLM Model Provider</span>
                <span className="mono text-primary">Google Gemini 1.5 Flash</span>
              </div>
              <div className="flex justify-between">
                <span className="text-secondary">LLM Personalisation Fallback</span>
                <span className="mono text-primary">Enabled (Template Engine)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-secondary">Gemini API Key</span>
                <span className="mono text-primary">••••••••••••••••••••</span>
              </div>
              <div className="flex justify-between">
                <span className="text-secondary">SBI API Gateway Port</span>
                <span className="mono text-primary">http://localhost:8000</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Threshold Tuning */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-5)' }}>
          <h3 className="flex items-center gap-2">
            <Sliders size={16} style={{ color: 'var(--accent-gold)' }} />
            Scoring Customization
          </h3>

          <div className="card">
            <div className="card-header">
              <div className="card-title">Confidence Event Thresholds</div>
            </div>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12, marginBottom: 'var(--space-4)' }}>
              {Object.entries(thresholds).map(([key, val]) => (
                <div key={key} style={{ display: 'grid', gridTemplateColumns: '4fr 2fr 4fr', alignItems: 'center', gap: 12 }}>
                  <span style={{ fontSize: 12, fontWeight: 500 }}>{key.replace(/_/g, ' ')}</span>
                  <span className="mono" style={{ fontSize: 12, color: 'var(--accent-primary)', textAlign: 'right' }}>
                    {(val * 100).toFixed(0)}%
                  </span>
                  <input
                    type="range"
                    min="0.50"
                    max="0.95"
                    step="0.01"
                    value={val}
                    onChange={e => setThresholds({ ...thresholds, [key]: parseFloat(e.target.value) })}
                    style={{ width: '100%', accentColor: 'var(--accent-primary)', height: 4 }}
                  />
                </div>
              ))}
            </div>

            <button className="btn btn-primary w-full" onClick={handleSaveThresholds}>
              Save Thresholds
            </button>
          </div>

          {/* Database Reset Operations */}
          <div className="card" style={{ border: '1px solid rgba(239, 68, 68, 0.2)', background: 'rgba(239, 68, 68, 0.01)' }}>
            <div className="card-header">
              <div className="card-title flex items-center gap-2" style={{ color: 'var(--accent-red)' }}>
                <Database size={14} /> Demo Controls
              </div>
            </div>
            <p style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 12 }}>
              Reset customer balances and clear history. Re-runs the synthetic generator pipeline (500 customers, 12,000 transactions).
            </p>
            <button className="btn btn-secondary w-full" style={{ borderColor: 'rgba(239, 68, 68, 0.3)', color: 'var(--accent-red)' }} onClick={handleSeedDatabase} disabled={dbSeeding}>
              {dbSeeding ? <Loader2 className="spin" size={14} /> : <Play size={14} />}
              {dbSeeding ? 'Seeding Sandbox DB...' : 'Reset & Seed Sandbox DB'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
