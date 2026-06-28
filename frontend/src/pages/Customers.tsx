import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Search, Plus, User, CreditCard, Clock, MessageSquare, Loader2, Sparkles, AlertCircle } from 'lucide-react';
import { fetchCustomers, fetchCustomer, simulateTransaction } from '../api/client';
import { 
  segmentBadgeClass, 
  maskAccount, 
  formatCurrency, 
  timeAgo, 
  eventBadgeClass,
  nudgeStatusChipClass,
  humanizeFeatureName 
} from '../lib/utils';
import { EVENT_LABELS } from '../types';
import toast from 'react-hot-toast';

export default function Customers() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState('');
  const [segmentFilter, setSegmentFilter] = useState('ALL');
  const [selectedCustomerId, setSelectedCustomerId] = useState<string | null>(null);
  const [showSimulate, setShowSimulate] = useState(false);
  const [simCategory, setSimCategory] = useState('MEDICAL');
  const [simAmount, setSimAmount] = useState('35000');
  const [simMerchant, setSimMerchant] = useState('Apollo Hospitals');

  // Fetch all customers for left sidebar
  const { data: customersData, isLoading: loadingList } = useQuery({
    queryKey: ['customers', search, segmentFilter],
    queryFn: () => fetchCustomers({
      page_size: 50,
      segment: segmentFilter !== 'ALL' ? segmentFilter : undefined,
    }),
  });

  // Fetch selected customer details
  const { data: customer, isLoading: loadingDetail } = useQuery({
    queryKey: ['customer', selectedCustomerId],
    queryFn: () => selectedCustomerId ? fetchCustomer(selectedCustomerId) : Promise.resolve(null),
    enabled: !!selectedCustomerId,
  });

  const simMutation = useMutation({
    mutationFn: () => {
      if (!selectedCustomerId) return Promise.reject();
      return simulateTransaction(selectedCustomerId, {
        amount: parseFloat(simAmount),
        category: simCategory,
        merchant_name: simMerchant,
        transaction_type: 'DEBIT',
        channel: 'UPI',
      });
    },
    onSuccess: (data) => {
      toast.success('Transaction simulated!');
      queryClient.invalidateQueries({ queryKey: ['customer', selectedCustomerId] });
      queryClient.invalidateQueries({ queryKey: ['events'] });
      queryClient.invalidateQueries({ queryKey: ['analytics-overview'] });
      setShowSimulate(false);
    },
    onError: () => {
      toast.error('Simulation failed');
    }
  });

  const customers = customersData?.items || [];
  
  // Filter list by search term client-side for immediate responsiveness
  const filteredCustomers = customers.filter(c => 
    c.name.toLowerCase().includes(search.toLowerCase()) ||
    c.account_number.includes(search)
  );

  // Auto-select first customer if none selected yet
  if (!selectedCustomerId && filteredCustomers.length > 0) {
    setSelectedCustomerId(filteredCustomers[0].id);
  }

  const handleSimCategoryChange = (val: string) => {
    setSimCategory(val);
    const suggestions: Record<string, string> = {
      MEDICAL: 'Apollo Hospitals',
      JEWELLERY: 'Tanishq Jewellers',
      EDUCATION: 'DPS School Fees',
      TRAVEL: 'MakeMyTrip',
      SALARY: 'Employer Salary Credit',
      RENT: 'Landlord Rent',
      EMI: 'Home Loan EMI',
      RETAIL: 'Amazon India',
    };
    setSimMerchant(suggestions[val] || '');
  };

  return (
    <div className="grid-7-5" style={{ height: 'calc(100vh - 90px)', gap: 'var(--space-6)' }}>
      {/* Sidebar List */}
      <div className="card" style={{ padding: 'var(--space-5)', display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden' }}>
        <div className="mb-4">
          <h3 className="mb-2">Customer Base</h3>
          <div style={{ position: 'relative', marginBottom: 'var(--space-2)' }}>
            <Search size={14} style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              className="input"
              placeholder="Search name or account..."
              value={search}
              onChange={e => setSearch(e.target.value)}
              style={{ paddingLeft: 32 }}
            />
          </div>
          <div className="filter-pills">
            {['ALL', 'MASS', 'PREMIUM', 'HNI'].map(seg => (
              <button
                key={seg}
                className={`filter-pill ${segmentFilter === seg ? 'active' : ''}`}
                onClick={() => setSegmentFilter(seg)}
                style={{ padding: '2px 8px', fontSize: 11 }}
              >
                {seg}
              </button>
            ))}
          </div>
        </div>

        <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 2 }}>
          {loadingList ? (
            <div style={{ padding: 'var(--space-6)', textAlign: 'center', color: 'var(--text-muted)' }}>
              <Loader2 size={20} className="spin" style={{ margin: '0 auto var(--space-2)' }} />
              Loading customer directory...
            </div>
          ) : filteredCustomers.length === 0 ? (
            <div style={{ padding: 'var(--space-6)', textAlign: 'center', color: 'var(--text-muted)' }}>
              No customers found
            </div>
          ) : (
            filteredCustomers.map(c => (
              <div
                key={c.id}
                onClick={() => setSelectedCustomerId(c.id)}
                className="event-feed-item"
                style={{
                  borderRadius: 'var(--radius-md)',
                  background: selectedCustomerId === c.id ? 'var(--bg-hover)' : 'transparent',
                  borderLeft: selectedCustomerId === c.id ? '3px solid var(--accent-primary)' : '3px solid transparent',
                  padding: '10px var(--space-3)',
                }}
              >
                <div style={{ flex: 1 }}>
                  <div style={{ fontWeight: 500, fontSize: 13 }}>{c.name}</div>
                  <div className="mono text-xs text-muted">{maskAccount(c.account_number)}</div>
                </div>
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 4 }}>
                  <span className={segmentBadgeClass(c.segment)}>{c.segment}</span>
                  {c.latest_event_type && (
                    <span className={eventBadgeClass(c.latest_event_type)} style={{ fontSize: 9, padding: '1px 4px' }}>
                      {c.latest_event_type.replace(/_/g, ' ')}
                    </span>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Detail View */}
      <div style={{ display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden' }}>
        {loadingDetail ? (
          <div className="card" style={{ flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Loader2 size={24} className="spin" />
          </div>
        ) : customer ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--space-4)', height: '100%', overflowY: 'auto', paddingBottom: 'var(--space-6)' }}>
            
            {/* Customer Overview Card */}
            <div className="card">
              <div className="flex items-start justify-between">
                <div>
                  <div className="flex items-center gap-3">
                    <h2>{customer.name}</h2>
                    <span className={segmentBadgeClass(customer.segment)}>{customer.segment}</span>
                  </div>
                  <div className="mono text-secondary mt-1">
                    Ac. No: {customer.account_number} · Type: {customer.account_type}
                  </div>
                  <div className="text-xs text-muted mt-2">
                    KYC Status: <span style={{ color: 'var(--accent-teal)' }}>{customer.kyc_status}</span> · 
                    YONO Active: <span>{customer.yono_active ? 'Yes' : 'No'}</span> · 
                    WhatsApp: <span>{customer.whatsapp_opted_in ? 'Opted In' : 'No'}</span>
                  </div>
                </div>
                <button className="btn btn-primary" onClick={() => setShowSimulate(true)}>
                  <Plus size={14} /> Simulate Txn
                </button>
              </div>
            </div>

            {/* Simulation Overlay Box */}
            {showSimulate && (
              <div className="card" style={{ border: '1px solid var(--border-active)', background: 'rgba(255, 255, 255, 0.03)' }}>
                <div className="card-header">
                  <div className="card-title">Quick Simulate Transaction</div>
                  <button className="btn btn-secondary btn-sm" onClick={() => setShowSimulate(false)}>Cancel</button>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 'var(--space-3)', marginBottom: 'var(--space-3)' }}>
                  <div>
                    <label style={{ fontSize: 11, color: 'var(--text-secondary)', display: 'block', marginBottom: 4 }}>Category</label>
                    <select className="input select" value={simCategory} onChange={e => handleSimCategoryChange(e.target.value)}>
                      {['MEDICAL', 'JEWELLERY', 'EDUCATION', 'TRAVEL', 'SALARY', 'RENT', 'EMI', 'RETAIL'].map(cat => (
                        <option key={cat} value={cat}>{cat}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label style={{ fontSize: 11, color: 'var(--text-secondary)', display: 'block', marginBottom: 4 }}>Amount (₹)</label>
                    <input className="input mono" type="number" value={simAmount} onChange={e => setSimAmount(e.target.value)} />
                  </div>
                  <div>
                    <label style={{ fontSize: 11, color: 'var(--text-secondary)', display: 'block', marginBottom: 4 }}>Merchant</label>
                    <input className="input" value={simMerchant} onChange={e => setSimMerchant(e.target.value)} />
                  </div>
                </div>
                <button className="btn btn-primary w-full btn-sm" onClick={() => simMutation.mutate()} disabled={simMutation.isPending}>
                  {simMutation.isPending ? <Loader2 size={12} className="spin" /> : 'Inject & Run Engine'}
                </button>
              </div>
            )}

            {/* Feature Vector */}
            <div className="card">
              <div className="card-header">
                <div className="card-title flex items-center gap-2">
                  <Sparkles size={16} style={{ color: 'var(--accent-gold)' }} />
                  Engineered Feature Signals
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 'var(--space-2)' }}>
                {Object.entries(customer.features || {}).map(([key, val]) => (
                  <div key={key} style={{ padding: '8px 12px', background: 'var(--bg-tertiary)', border: '1px solid var(--border)', borderRadius: 'var(--radius-md)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{humanizeFeatureName(key)}</span>
                    <span className="mono" style={{ fontSize: 12, fontWeight: 600, color: typeof val === 'boolean' ? (val ? 'var(--accent-teal)' : 'var(--text-muted)') : 'var(--text-primary)' }}>
                      {typeof val === 'boolean' ? (val ? 'TRUE' : 'FALSE') : typeof val === 'number' && key.includes('spend') ? formatCurrency(val) : val}
                    </span>
                  </div>
                ))}
                {Object.keys(customer.features || {}).length === 0 && (
                  <div style={{ gridColumn: 'span 2', color: 'var(--text-muted)', fontSize: 12, textAlign: 'center', padding: 20 }}>
                    No features computed yet.
                  </div>
                )}
              </div>
            </div>

            {/* Transactions & Events Grid */}
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 'var(--space-4)' }}>
              
              {/* Transactions */}
              <div className="card" style={{ display: 'flex', flexDirection: 'column' }}>
                <div className="card-header">
                  <div className="card-title flex items-center gap-2">
                    <CreditCard size={14} /> Transactions
                  </div>
                </div>
                <div style={{ flex: 1, maxHeight: 250, overflowY: 'auto' }}>
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Details</th>
                        <th style={{ textAlign: 'right' }}>Amount</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(customer.transactions || []).map((t: any) => (
                        <tr key={t.id}>
                          <td>
                            <div style={{ fontWeight: 500, fontSize: 12 }}>{t.merchant_name || t.category}</div>
                            <div className="text-xs text-muted">{t.channel} · {t.transaction_date ? new Date(t.transaction_date).toLocaleDateString() : ''}</div>
                          </td>
                          <td className={`amount ${t.transaction_type === 'CREDIT' ? 'credit' : 'debit'}`} style={{ fontSize: 12 }}>
                            {t.transaction_type === 'CREDIT' ? '+' : '-'}{formatCurrency(t.amount)}
                          </td>
                        </tr>
                      ))}
                      {(customer.transactions || []).length === 0 && (
                        <tr>
                          <td colSpan={2} style={{ textAlign: 'center', color: 'var(--text-muted)', fontSize: 11, padding: 20 }}>No transactions.</td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Life Events */}
              <div className="card" style={{ display: 'flex', flexDirection: 'column' }}>
                <div className="card-header">
                  <div className="card-title flex items-center gap-2">
                    <Clock size={14} /> Detected Events
                  </div>
                </div>
                <div style={{ flex: 1, maxHeight: 250, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 'var(--space-2)' }}>
                  {(customer.life_events || []).map((e: any) => (
                    <div key={e.id} style={{ padding: '8px 12px', border: '1px solid var(--border)', borderRadius: 'var(--radius-md)', background: 'var(--bg-tertiary)' }}>
                      <div className="flex items-center justify-between">
                        <span className={eventBadgeClass(e.event_type)}>{EVENT_LABELS[e.event_type] || e.event_type}</span>
                        <span className="mono" style={{ fontSize: 11 }}>{(e.confidence_score * 100).toFixed(0)}%</span>
                      </div>
                      <div className="flex justify-between items-center mt-2" style={{ fontSize: 10, color: 'var(--text-muted)' }}>
                        <span>Status: <span style={{ color: 'var(--text-primary)' }}>{e.status}</span></span>
                        <span>{timeAgo(e.detected_at)}</span>
                      </div>
                    </div>
                  ))}
                  {(customer.life_events || []).length === 0 && (
                    <div style={{ color: 'var(--text-muted)', fontSize: 11, textAlign: 'center', padding: 20 }}>No life events detected.</div>
                  )}
                </div>
              </div>

            </div>

            {/* Nudge History */}
            <div className="card">
              <div className="card-header">
                <div className="card-title flex items-center gap-2">
                  <MessageSquare size={14} /> Campaign Nudges Delivered
                </div>
              </div>
              <div style={{ maxHeight: 200, overflowY: 'auto' }}>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Product Recommended</th>
                      <th>Message</th>
                      <th>Channel</th>
                      <th>Status</th>
                      <th>Sent</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(customer.nudges || []).map((n: any) => (
                      <tr key={n.id}>
                        <td style={{ fontSize: 12, fontWeight: 500 }}>{n.product_recommended}</td>
                        <td style={{ fontSize: 12, color: 'var(--text-secondary)', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={n.message_text}>
                          {n.message_text || '—'}
                        </td>
                        <td style={{ fontSize: 12 }}>{n.channel}</td>
                        <td><span className={nudgeStatusChipClass(n.status)}>{n.status}</span></td>
                        <td className="text-xs text-muted" style={{ whiteSpace: 'nowrap' }}>{timeAgo(n.sent_at)}</td>
                      </tr>
                    ))}
                    {(customer.nudges || []).length === 0 && (
                      <tr>
                        <td colSpan={5} style={{ textAlign: 'center', color: 'var(--text-muted)', fontSize: 11, padding: 20 }}>No nudges sent yet.</td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>

          </div>
        ) : (
          <div className="card" style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)' }}>
            <User size={32} style={{ marginBottom: 8 }} />
            No customer selected.
          </div>
        )}
      </div>
    </div>
  );
}
