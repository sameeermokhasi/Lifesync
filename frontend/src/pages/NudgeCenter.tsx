import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Search, MessageSquare, Shield, Clock, X, Loader2, ArrowUpRight, Check, Eye } from 'lucide-react';
import { fetchNudges, submitNudgeFeedback } from '../api/client';
import { nudgeStatusChipClass, segmentBadgeClass, timeAgo } from '../lib/utils';
import { EVENT_COLORS, EVENT_LABELS } from '../types';
import toast from 'react-hot-toast';

export default function NudgeCenter() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [channelFilter, setChannelFilter] = useState('ALL');
  const [selectedNudge, setSelectedNudge] = useState<any>(null);

  const { data, isLoading } = useQuery({
    queryKey: ['nudges', statusFilter, channelFilter],
    queryFn: () => fetchNudges({
      page_size: 50,
      status: statusFilter !== 'ALL' ? statusFilter : undefined,
      channel: channelFilter !== 'ALL' ? channelFilter : undefined,
    }),
    refetchInterval: 10000,
  });

  const feedbackMutation = useMutation({
    mutationFn: ({ nudgeId, response }: { nudgeId: string; response: string }) =>
      submitNudgeFeedback(nudgeId, { response_type: response }),
    onSuccess: (data) => {
      toast.success(`Nudge feedback updated: ${data.status}`);
      queryClient.invalidateQueries({ queryKey: ['nudges'] });
      // Invalidate customer and dashboard views
      queryClient.invalidateQueries({ queryKey: ['analytics-overview'] });
      if (selectedNudge) {
        setSelectedNudge({ ...selectedNudge, status: data.status, response_type: selectedNudge.response_type });
      }
    },
    onError: () => toast.error('Failed to submit feedback'),
  });

  const nudges = data?.items || [];
  
  // Client-side quick filter
  const filteredNudges = nudges.filter(n =>
    (n.customer_name || '').toLowerCase().includes(search.toLowerCase()) ||
    (n.product_recommended || '').toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div>
      {/* Search & Filters */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div style={{ position: 'relative' }}>
            <Search size={16} style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              className="input"
              placeholder="Search by customer or product..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              style={{ paddingLeft: 34, width: 280 }}
            />
          </div>
          
          <div className="filter-pills">
            {['ALL', 'SMS', 'WHATSAPP', 'YONO', 'EMAIL'].map(ch => (
              <button
                key={ch}
                className={`filter-pill ${channelFilter === ch ? 'active' : ''}`}
                onClick={() => setChannelFilter(ch)}
              >
                {ch}
              </button>
            ))}
          </div>

          <div className="filter-pills" style={{ borderLeft: '1px solid var(--border)', paddingLeft: 'var(--space-3)' }}>
            {['ALL', 'SENT', 'DELIVERED', 'ACCEPTED', 'REJECTED', 'OPTED_OUT'].map(status => (
              <button
                key={status}
                className={`filter-pill ${statusFilter === status ? 'active' : ''}`}
                onClick={() => setStatusFilter(status)}
              >
                {status}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Nudges Table */}
      <div className="card" style={{ padding: 0 }}>
        <table className="data-table">
          <thead>
            <tr>
              <th>Customer</th>
              <th>Trigger Event</th>
              <th>Recommended Product</th>
              <th>Channel</th>
              <th>Status</th>
              <th>Sent Time</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredNudges.map((n: any) => (
              <tr key={n.id}>
                <td>
                  <div style={{ fontWeight: 500 }}>{n.customer_name}</div>
                  <div className="text-xs text-muted mono">ID: {n.id.substring(0, 8)}...</div>
                </td>
                <td>
                  {n.event_type ? (
                    <span style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: 4,
                      fontSize: 11,
                      color: EVENT_COLORS[n.event_type] || 'var(--text-secondary)'
                    }}>
                      <div style={{ width: 6, height: 6, borderRadius: '50%', background: EVENT_COLORS[n.event_type] }} />
                      {EVENT_LABELS[n.event_type] || n.event_type}
                    </span>
                  ) : '—'}
                </td>
                <td>
                  <div style={{ fontWeight: 500 }}>{n.product_recommended}</div>
                </td>
                <td className="mono text-xs">{n.channel}</td>
                <td>
                  <span className={nudgeStatusChipClass(n.status)}>{n.status}</span>
                </td>
                <td className="text-xs text-muted">{timeAgo(n.sent_at)}</td>
                <td>
                  <button className="btn btn-secondary btn-sm" onClick={() => setSelectedNudge(n)}>
                    <Eye size={12} /> Inspect
                  </button>
                </td>
              </tr>
            ))}
            {filteredNudges.length === 0 && (
              <tr>
                <td colSpan={7} style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>
                  {isLoading ? 'Loading nudges...' : 'No campaigns active or found'}
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Inspect Modal */}
      {selectedNudge && (
        <div className="modal-overlay" onClick={() => setSelectedNudge(null)}>
          <div className="modal" style={{ width: '800px', maxWidth: '95vw' }} onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3 className="modal-title">Nudge Inspector</h3>
              <button className="btn btn-secondary btn-sm" onClick={() => setSelectedNudge(null)}><X size={14} /></button>
            </div>

            <div className="grid-2" style={{ gap: 'var(--space-5)', alignItems: 'stretch' }}>
              
              {/* Left Column: Details & Preview */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
                <div>
                  <h4 style={{ color: 'var(--text-secondary)', marginBottom: 4 }}>Campaign Target</h4>
                  <div style={{ fontSize: 16, fontWeight: 600 }}>{selectedNudge.customer_name}</div>
                  <div className="text-xs text-muted mt-1">
                    Channel: <span className="mono">{selectedNudge.channel}</span> · Status: <span className={nudgeStatusChipClass(selectedNudge.status)}>{selectedNudge.status}</span>
                  </div>
                </div>

                {/* Device Mock Message Preview */}
                <div>
                  <h4 style={{ color: 'var(--text-secondary)', marginBottom: 8 }}>Visual Delivery Preview</h4>
                  <MockDevice channel={selectedNudge.channel} message={selectedNudge.message_text} product={selectedNudge.product_recommended} />
                </div>

                {/* Simulation Control */}
                {['SENT', 'DELIVERED', 'READ'].includes(selectedNudge.status) && (
                  <div style={{ border: '1px solid var(--border)', borderRadius: 'var(--radius-md)', padding: 'var(--space-4)', background: 'var(--bg-tertiary)' }}>
                    <h4 style={{ fontSize: 13, marginBottom: 8, display: 'flex', items: 'center', gap: 6 }}>
                      <Shield size={14} style={{ color: 'var(--accent-gold)' }} /> Simulate User Reaction
                    </h4>
                    <p style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 12 }}>
                      Simulate how the customer interacts with this nudge on their device.
                    </p>
                    <div style={{ display: 'flex', gap: 'var(--space-2)' }}>
                      <button
                        className="btn btn-primary btn-sm flex-1"
                        style={{ background: 'var(--accent-green)', borderColor: 'var(--accent-green)' }}
                        onClick={() => feedbackMutation.mutate({ nudgeId: selectedNudge.id, response: 'ACCEPTED' })}
                        disabled={feedbackMutation.isPending}
                      >
                        Accept Offer
                      </button>
                      <button
                        className="btn btn-secondary btn-sm flex-1"
                        onClick={() => feedbackMutation.mutate({ nudgeId: selectedNudge.id, response: 'REJECTED' })}
                        disabled={feedbackMutation.isPending}
                      >
                        Reject
                      </button>
                      {selectedNudge.channel === 'WHATSAPP' && (
                        <button
                          className="btn btn-secondary btn-sm"
                          style={{ color: 'var(--accent-red)' }}
                          onClick={() => feedbackMutation.mutate({ nudgeId: selectedNudge.id, response: 'OPTED_OUT' })}
                          disabled={feedbackMutation.isPending}
                        >
                          Opt-Out
                        </button>
                      )}
                    </div>
                  </div>
                )}
              </div>

              {/* Right Column: Agent Execution Trace */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)' }}>
                <h4 style={{ color: 'var(--text-secondary)' }}>Agent Execution Flow</h4>
                <div style={{ flex: 1, maxHeight: 420, overflowY: 'auto' }}>
                  <AgentTraceList trace={selectedNudge.agent_trace} />
                </div>
              </div>

            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function MockDevice({ channel, message, product }: { channel: string; message?: string; product?: string }) {
  const cleanMsg = message || `Here is a custom offer for ${product}`;

  if (channel === 'WHATSAPP') {
    return (
      <div className="device-preview-screen" style={{ background: '#0b141a', paddingTop: 24 }}>
        <div className="device-notch" />
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 11, borderBottom: '1px solid rgba(255,255,255,0.06)', paddingBottom: 6, marginBottom: 8 }}>
          <span style={{ fontWeight: 600, color: 'white' }}>💬 SBI Personal Assistant</span>
          <span style={{ color: 'var(--text-muted)' }}>Online</span>
        </div>
        <div className="whatsapp-bubble">
          {cleanMsg}
          <div style={{ textAlign: 'right', fontSize: 9, color: 'rgba(255,255,255,0.4)', marginTop: 4, display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: 2 }}>
            <span>{new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
            <span style={{ color: '#34b7f1', fontWeight: 'bold' }}>✓✓</span>
          </div>
        </div>
      </div>
    );
  }

  if (channel === 'SMS') {
    return (
      <div className="device-preview-screen" style={{ background: '#000000', paddingTop: 24 }}>
        <div className="device-notch" />
        <div style={{ textAlign: 'center', fontSize: 11, color: '#8e8e93', borderBottom: '1px solid rgba(255,255,255,0.05)', paddingBottom: 6, marginBottom: 8 }}>
          SBI Campaign SMS
        </div>
        <div className="sms-bubble">
          {cleanMsg}
        </div>
      </div>
    );
  }

  // YONO app notification
  return (
    <div className="device-preview-screen" style={{ background: 'linear-gradient(180deg, #1e1b4b 0%, #030712 100%)', paddingTop: 24 }}>
      <div className="device-notch" />
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 11, marginBottom: 6 }}>
        <span style={{ fontSize: 11, fontWeight: 700, letterSpacing: '0.05em', color: '#ffb500' }}>SBI yono</span>
        <span style={{ fontSize: 10, color: 'var(--text-muted)' }}>now</span>
      </div>
      <div className="push-bubble">
        <div style={{ fontSize: 13, fontWeight: 600, color: 'white', marginBottom: 2 }}>{product} Offer</div>
        <div style={{ fontSize: 11.5, color: 'var(--text-secondary)', lineHeight: '1.4' }}>{cleanMsg}</div>
      </div>
    </div>
  );
}

function AgentTraceList({ trace }: { trace?: any[] }) {
  const [openNode, setOpenNode] = useState<number | null>(null);

  if (!trace || trace.length === 0) {
    return <div style={{ color: 'var(--text-muted)', fontSize: 13, textAlign: 'center', padding: 20 }}>No graph trace records found.</div>;
  }

  const humanize = (name: string) => {
    return name.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
  };

  return (
    <div className="trace-timeline">
      {trace.map((node: any, i: number) => {
        const isPassed = node.status === 'PASSED' || node.status === 'COMPLETED' || node.status === 'APPROVED';
        const isBlocked = node.status === 'BLOCKED' || node.status === 'FAILED';
        const isSkipped = node.status === 'SKIPPED';
        
        let borderClass = 'completed';
        if (isPassed) borderClass = 'passed';
        else if (isBlocked) borderClass = 'blocked';
        else if (isSkipped) borderClass = 'skipped';

        return (
          <div key={i}
            className={`trace-node ${borderClass}`}
            onClick={() => setOpenNode(openNode === i ? null : i)}
          >
            <div className="trace-node-header">
              <span className="trace-node-name" style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span style={{
                  width: 6, height: 6, borderRadius: '50%',
                  background: isPassed ? 'var(--accent-green)' : isBlocked ? 'var(--accent-red)' : 'var(--text-muted)'
                }} />
                {humanize(node.node)}
              </span>
              <span className="trace-node-duration">{node.duration_ms}ms</span>
            </div>
            <div className="trace-node-detail">{node.output_summary}</div>
            
            {openNode === i && node.details && (
              <pre style={{
                marginTop: 8, padding: 8, background: 'var(--bg-primary)',
                borderRadius: 4, fontSize: 11, fontFamily: 'var(--font-mono)',
                color: 'var(--text-secondary)', overflow: 'auto', maxHeight: 150
              }}>
                {JSON.stringify(node.details, null, 2)}
              </pre>
            )}
          </div>
        );
      })}
    </div>
  );
}
