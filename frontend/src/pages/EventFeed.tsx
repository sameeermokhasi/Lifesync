import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { motion, AnimatePresence } from 'framer-motion';
import { Search, SlidersHorizontal, X, Loader2, CheckCircle2, Play } from 'lucide-react';
import { fetchEvents, actionEvent } from '../api/client';
import { eventBadgeClass, confidenceLevel, maskAccount, timeAgo, segmentBadgeClass, humanizeFeatureName } from '../lib/utils';
import { EVENT_LABELS, LifeEvent, AgentTraceNode } from '../types';
import toast from 'react-hot-toast';
import { useDashboardStore } from '../store/dashboardStore';
import SimulateModal from '../components/SimulateModal';

const EVENT_FILTERS = ['All', 'MARRIAGE', 'NEW_CHILD', 'JOB_LOSS', 'HOME_PURCHASE', 'EDUCATION_START', 'MEDICAL_CRISIS'];

export default function EventFeed() {
  const queryClient = useQueryClient();
  const [filter, setFilter] = useState('All');
  const [search, setSearch] = useState('');
  const simulateModalOpen = useDashboardStore(s => s.simulateModalOpen);
  const setSimulateModalOpen = useDashboardStore(s => s.setSimulateModalOpen);
  const [selectedEvent, setSelectedEvent] = useState<any>(null);
  const [slideTab, setSlideTab] = useState('overview');

  const { data, isLoading } = useQuery({
    queryKey: ['events', filter, search],
    queryFn: () => fetchEvents({
      page_size: 50,
      event_type: filter !== 'All' ? filter : undefined,
    }),
    refetchInterval: 10000,
  });

  const actionMutation = useMutation({
    mutationFn: (eventId: string) => actionEvent(eventId),
    onSuccess: (data) => {
      toast.success('Agent pipeline completed');
      queryClient.invalidateQueries({ queryKey: ['events'] });
      if (selectedEvent) {
        setSelectedEvent({ ...selectedEvent, agent_trace: data.agent_trace, status: 'ACTIONED' });
      }
    },
    onError: () => toast.error('Agent pipeline failed'),
  });

  const events = data?.items || [];

  return (
    <div>
      {/* Top Bar */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div style={{ position: 'relative' }}>
            <Search size={16} style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              className="input"
              placeholder="Search customer name or account..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              style={{ paddingLeft: 34, width: 280 }}
            />
          </div>
          <div className="filter-pills">
            {EVENT_FILTERS.map(f => (
              <button
                key={f}
                className={`filter-pill ${filter === f ? 'active' : ''}`}
                onClick={() => setFilter(f)}
              >
                {f === 'All' ? 'All' : EVENT_LABELS[f] || f}
              </button>
            ))}
          </div>
        </div>
        <button className="btn btn-primary" onClick={() => setSimulateModalOpen(true)}>
          <SlidersHorizontal size={14} /> Simulate Event
        </button>
      </div>

      {/* Events Table */}
      <div className="card" style={{ padding: 0 }}>
        <table className="data-table">
          <thead>
            <tr>
              <th>Customer</th>
              <th>Event Type</th>
              <th>Confidence</th>
              <th>Top Signal</th>
              <th>Detected</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {events.map((event: any) => (
              <tr key={event.id} style={event.status === 'DETECTED' ? {borderLeft:'3px solid var(--accent-teal)'} : {}}>
                <td>
                  <div style={{fontWeight:500}}>{event.customer_name || '—'}</div>
                  <div className="text-xs text-muted mono">{maskAccount(event.customer_account)}</div>
                  {event.customer_segment && (
                    <span className={segmentBadgeClass(event.customer_segment)} style={{marginTop:2}}>
                      {event.customer_segment}
                    </span>
                  )}
                </td>
                <td><span className={eventBadgeClass(event.event_type)}>{event.event_type.replace(/_/g,' ')}</span></td>
                <td>
                  <div className="confidence-bar">
                    <div className="confidence-bar-track">
                      <div
                        className={`confidence-bar-fill ${confidenceLevel(event.confidence_score)}`}
                        style={{ width: `${event.confidence_score * 100}%` }}
                      />
                    </div>
                    <span className="confidence-value mono">{(event.confidence_score * 100).toFixed(1)}%</span>
                  </div>
                </td>
                <td className="text-sm text-secondary" style={{maxWidth:180}}>
                  {event.top_features?.[0]?.label || '—'}
                </td>
                <td className="text-sm text-muted">{timeAgo(event.detected_at)}</td>
                <td><span className={`chip ${(event.status||'detected').toLowerCase()}`}>{event.status}</span></td>
                <td>
                  <div className="flex gap-2">
                    <button className="btn btn-secondary btn-sm" onClick={() => { setSelectedEvent(event); setSlideTab('overview'); }}>
                      View
                    </button>
                    {event.status === 'DETECTED' && (
                      <button
                        className="btn btn-primary btn-sm"
                        onClick={() => actionMutation.mutate(event.id)}
                        disabled={actionMutation.isPending}
                      >
                        {actionMutation.isPending ? <Loader2 size={12} className="spin" /> : <Play size={12} />}
                        Agent
                      </button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
            {events.length === 0 && (
              <tr><td colSpan={7} style={{textAlign:'center',padding:40,color:'var(--text-muted)'}}>
                {isLoading ? 'Loading events...' : 'No events found'}
              </td></tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Simulate Modal */}
      <AnimatePresence>
        {simulateModalOpen && <SimulateModal onClose={() => setSimulateModalOpen(false)} />}
      </AnimatePresence>

      {/* Slide-Over Panel */}
      <AnimatePresence>
        {selectedEvent && (
          <motion.div
            className="slide-over"
            initial={{ x: 520 }} animate={{ x: 0 }} exit={{ x: 520 }}
            transition={{ type: 'spring', damping: 25, stiffness: 250 }}
          >
            <div className="slide-over-header">
              <h3>{selectedEvent.customer_name || 'Event Details'}</h3>
              <button className="btn btn-secondary btn-sm" onClick={() => setSelectedEvent(null)}>
                <X size={14} />
              </button>
            </div>
            <div style={{ padding: '0 var(--space-5)' }}>
              <div className="tabs">
                {['overview', 'shap', 'trace'].map(tab => (
                  <button key={tab} className={`tab ${slideTab === tab ? 'active' : ''}`}
                    onClick={() => setSlideTab(tab)}>
                    {tab === 'overview' ? 'Overview' : tab === 'shap' ? 'SHAP Explanation' : 'Agent Trace'}
                  </button>
                ))}
              </div>
            </div>
            <div className="slide-over-body">
              {slideTab === 'overview' && (
                <div>
                  <div className="mb-4">
                    <span className={eventBadgeClass(selectedEvent.event_type)} style={{fontSize:12,padding:'4px 12px'}}>
                      {selectedEvent.event_type?.replace(/_/g, ' ')}
                    </span>
                    <span className="mono" style={{fontSize:24,marginLeft:12}}>
                      {(selectedEvent.confidence_score * 100).toFixed(1)}%
                    </span>
                  </div>
                  <h4 className="mb-2">What we detected</h4>
                  <ul style={{listStyle:'disc',paddingLeft:20,color:'var(--text-secondary)',fontSize:13}}>
                    {(selectedEvent.supporting_signals || []).slice(0, 5).map((s: any, i: number) => (
                      <li key={i} style={{marginBottom:4}}>
                        {typeof s === 'string' ? s : s.label || s.feature || JSON.stringify(s)}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
              {slideTab === 'shap' && (
                <div>
                  <h4 className="mb-4">Feature Contributions</h4>
                  {(selectedEvent.supporting_signals || []).map((s: any, i: number) => {
                    const label = typeof s === 'string' ? s : (s.label || s.feature || `Feature ${i}`);
                    const value = typeof s === 'object' ? (s.shap_value || s.importance || 0.5) : 0.5;
                    const positive = typeof s === 'object' ? (s.direction === 'up' || s.direction === 'positive') : true;
                    return (
                      <div key={i} className="flex items-center gap-3 mb-3">
                        <span className="text-sm" style={{minWidth:140,color:'var(--text-secondary)'}}>{label}</span>
                        <div style={{flex:1,height:8,background:'var(--border)',borderRadius:4,overflow:'hidden'}}>
                          <div style={{
                            height:'100%',
                            width:`${Math.min(Math.abs(value) * 100, 100)}%`,
                            background: positive ? 'var(--accent-primary)' : 'var(--accent-red)',
                            borderRadius:4,
                          }} />
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
              {slideTab === 'trace' && (
                <AgentTrace trace={selectedEvent.agent_trace} eventId={selectedEvent.id} />
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

function AgentTrace({ trace, eventId }: { trace?: AgentTraceNode[]; eventId: string }) {
  const [expanded, setExpanded] = useState<number | null>(null);
  const queryClient = useQueryClient();

  const actionMutation = useMutation({
    mutationFn: () => actionEvent(eventId),
    onSuccess: (data) => {
      toast.success('Agent pipeline completed');
      queryClient.invalidateQueries({ queryKey: ['events'] });
    },
  });

  if (!trace || trace.length === 0) {
    return (
      <div>
        <p className="text-secondary mb-4">No agent trace available. Trigger the agent pipeline to see results.</p>
        <button className="btn btn-primary" onClick={() => actionMutation.mutate()} disabled={actionMutation.isPending}>
          {actionMutation.isPending ? <Loader2 size={14} /> : <Play size={14} />}
          Run Agent Pipeline
        </button>
        {actionMutation.data && (
          <div className="mt-4">
            <AgentTrace trace={actionMutation.data.agent_trace} eventId={eventId} />
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="trace-timeline">
      {trace.map((node, i) => (
        <div key={i}
          className={`trace-node ${node.status?.toLowerCase() || 'completed'}`}
          onClick={() => setExpanded(expanded === i ? null : i)}
        >
          <div className="trace-node-header">
            <div className="flex items-center gap-2">
              <CheckCircle2 size={14} style={{
                color: node.status === 'PASSED' || node.status === 'COMPLETED' || node.status === 'APPROVED'
                  ? 'var(--accent-green)' : node.status === 'BLOCKED' ? 'var(--accent-red)' : 'var(--text-muted)'
              }} />
              <span className="trace-node-name">{humanizeFeatureName(node.node)}</span>
            </div>
            <span className="trace-node-duration">{node.duration_ms}ms</span>
          </div>
          <div className="trace-node-detail">{node.output_summary}</div>
          {expanded === i && node.details && (
            <pre style={{
              marginTop:8, padding:8, background:'var(--bg-primary)',
              borderRadius:4, fontSize:11, fontFamily:'var(--font-mono)',
              color:'var(--text-secondary)', overflow:'auto', maxHeight:200,
            }}>
              {JSON.stringify(node.details, null, 2)}
            </pre>
          )}
        </div>
      ))}
    </div>
  );
}
