import { useQuery } from '@tanstack/react-query';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, BarChart, Bar, AreaChart, Area } from 'recharts';
import { BarChart3, TrendingUp, Calendar, Zap, Percent } from 'lucide-react';
import { fetchAnalyticsOverview, fetchEventTimeline, fetchFunnel } from '../api/client';
import { EVENT_COLORS, EVENT_LABELS } from '../types';

const MONO_EVENT_COLORS: Record<string, string> = {
  MARRIAGE: '#ffffff',
  NEW_CHILD: '#e5e5e5',
  JOB_LOSS: '#a3a3a3',
  HOME_PURCHASE: '#737373',
  EDUCATION_START: '#d4d4d4',
  MEDICAL_CRISIS: '#525252',
  INCOME_SPIKE: '#ffffff',
  DIGITAL_ADOPTION: '#e5e5e5',
  TRAVEL_PATTERN: '#a3a3a3',
  RETIREMENT_APPROACHING: '#737373',
};

export default function Analytics() {
  // 1. Fetch Overview
  const { data: overview, isLoading: loadingOverview } = useQuery({
    queryKey: ['analytics-overview-full'],
    queryFn: fetchAnalyticsOverview,
    refetchInterval: 30000,
  });

  // 2. Fetch Timeline (30 days)
  const { data: timelineData, isLoading: loadingTimeline } = useQuery({
    queryKey: ['analytics-timeline'],
    queryFn: () => fetchEventTimeline(30),
    refetchInterval: 30000,
  });

  // 3. Fetch Funnel
  const { data: funnelData, isLoading: loadingFunnel } = useQuery({
    queryKey: ['analytics-funnel-full'],
    queryFn: fetchFunnel,
    refetchInterval: 30000,
  });

  // Transform timeline data from: [{date, event_type, count}] to: [{date, MARRIAGE: X, JOB_LOSS: Y}]
  const processTimeline = (raw: any[]) => {
    if (!raw || raw.length === 0) return [];
    
    const dateMap: Record<string, Record<string, number>> = {};
    const allEventTypes = new Set<string>();

    raw.forEach(item => {
      const d = item.date;
      const type = item.event_type;
      const count = item.count;
      allEventTypes.add(type);

      if (!dateMap[d]) {
        dateMap[d] = {};
      }
      dateMap[d][type] = count;
    });

    const formatted = Object.entries(dateMap).map(([date, counts]) => {
      const row: Record<string, any> = { date };
      allEventTypes.forEach(t => {
        row[t] = counts[t] || 0;
      });
      return row;
    });

    // Sort chronologically
    return formatted.sort((a, b) => a.date.localeCompare(b.date));
  };

  const formattedTimeline = processTimeline(timelineData || []);
  const eventTypesPresent = Array.from(new Set((timelineData || []).map((t: any) => t.event_type)));

  // Transform channel performance data
  const channelPerformance = Object.entries(overview?.conversion_by_channel || {}).map(([ch, data]: any) => ({
    channel: ch,
    sent: data.sent,
    accepted: data.accepted,
    rate: data.rate,
  }));

  const isLoading = loadingOverview || loadingTimeline || loadingFunnel;

  if (isLoading) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
        <div className="grid-4">
          <div className="skeleton" style={{ height: 100 }} />
          <div className="skeleton" style={{ height: 100 }} />
          <div className="skeleton" style={{ height: 100 }} />
          <div className="skeleton" style={{ height: 100 }} />
        </div>
        <div className="grid-2">
          <div className="skeleton skeleton-block" />
          <div className="skeleton skeleton-block" />
        </div>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-6)' }}>
      {/* KPI Stats */}
      <div className="grid-4">
        <div className="stat-card">
          <div className="stat-icon teal"><TrendingUp size={20} /></div>
          <div>
            <div className="stat-value mono">{overview?.total_customers || 0}</div>
            <div className="stat-label">Active Customers Indexed</div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon blue"><Calendar size={20} /></div>
          <div>
            <div className="stat-value mono">{overview?.events_detected_7d || 0}</div>
            <div className="stat-label">Events Triggered (7d)</div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon gold"><Zap size={20} /></div>
          <div>
            <div className="stat-value mono">{overview?.nudges_sent_7d || 0}</div>
            <div className="stat-label">Campaigns Broadcasted (7d)</div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon purple"><Percent size={20} /></div>
          <div>
            <div className="stat-value mono">{(overview?.nudge_acceptance_rate || 0).toFixed(1)}%</div>
            <div className="stat-label">Acceptance Rate (30d)</div>
          </div>
        </div>
      </div>

      {/* Row 2: Event Timeline Over Time */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">Daily Event Detection Trend (Last 30 Days)</div>
        </div>
        <div style={{ height: 320 }}>
          {formattedTimeline.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={formattedTimeline}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
                <XAxis dataKey="date" tick={{ fill: 'var(--text-secondary)', fontSize: 11 }} />
                <YAxis tick={{ fill: 'var(--text-secondary)', fontSize: 11 }} />
                <Tooltip
                  contentStyle={{
                    background: 'var(--bg-secondary)', border: '1px solid var(--border)',
                    borderRadius: 10, fontSize: 12, color: 'var(--text-primary)',
                    boxShadow: '0 10px 25px rgba(0,0,0,0.3)'
                  }}
                />
                <Legend wrapperStyle={{ fontSize: 11, color: '#94A3B8' }} />
                {eventTypesPresent.map((type: string) => (
                  <Line
                    key={type}
                    type="monotone"
                    dataKey={type}
                    name={EVENT_LABELS[type] || type}
                    stroke={MONO_EVENT_COLORS[type] || '#ffffff'}
                    strokeWidth={2}
                    dot={false}
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
              No timeline data found. Run simulations to view trends.
            </div>
          )}
        </div>
      </div>

      {/* Row 3: Pipeline Funnel + Channel Conversion */}
      <div className="grid-2">
        {/* Nudge Funnel Details */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">Nudge Pipeline Conversion Funnel</div>
          </div>
          <div style={{ height: 280 }}>
            {funnelData && funnelData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={funnelData} layout="vertical" margin={{ left: 80, right: 30 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" horizontal={false} />
                  <XAxis type="number" tick={{ fill: 'var(--text-secondary)', fontSize: 11 }} />
                  <YAxis type="category" dataKey="stage" tick={{ fill: 'var(--text-secondary)', fontSize: 12, fontWeight: 500 }} width={80} />
                  <Tooltip
                    contentStyle={{
                      background: 'var(--bg-secondary)', border: '1px solid var(--border)',
                      borderRadius: 10, fontSize: 12, color: 'var(--text-primary)',
                      boxShadow: '0 10px 25px rgba(0,0,0,0.3)'
                    }}
                  />
                  <Area dataKey="count" fill="rgba(255,255,255,0.06)" stroke="#ffffff" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
                No funnel metrics.
              </div>
            )}
          </div>
        </div>

        {/* Channel Conversion */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">Nudge Channel Conversion Rates</div>
          </div>
          <div style={{ height: 280 }}>
            {channelPerformance.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={channelPerformance} margin={{ top: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
                  <XAxis dataKey="channel" tick={{ fill: 'var(--text-secondary)', fontSize: 11 }} />
                  <YAxis unit="%" tick={{ fill: 'var(--text-secondary)', fontSize: 11 }} />
                  <Tooltip
                    contentStyle={{
                      background: 'var(--bg-secondary)', border: '1px solid var(--border)',
                      borderRadius: 10, fontSize: 12, color: 'var(--text-primary)',
                      boxShadow: '0 10px 25px rgba(0,0,0,0.3)'
                    }}
                  />
                  <Bar dataKey="rate" fill="#ffffff" name="Acceptance Rate (%)" radius={[4, 4, 0, 0]} barSize={40} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
                No channel analytics records yet.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
