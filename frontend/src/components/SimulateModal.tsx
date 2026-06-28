import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { X, Loader2, CheckCircle2 } from 'lucide-react';
import { fetchCustomers, simulateTransaction } from '../api/client';
import { eventBadgeClass } from '../lib/utils';
import toast from 'react-hot-toast';

interface SimulateModalProps {
  onClose: () => void;
}

export default function SimulateModal({ onClose }: SimulateModalProps) {
  const queryClient = useQueryClient();
  const [customerId, setCustomerId] = useState('');
  const [category, setCategory] = useState('MEDICAL');
  const [amount, setAmount] = useState('25000');
  const [merchant, setMerchant] = useState('Apollo Hospitals');
  const [result, setResult] = useState<any>(null);

  const { data: customers } = useQuery({
    queryKey: ['customers-dropdown'],
    queryFn: () => fetchCustomers({ page_size: 50 }),
  });

  const mutation = useMutation({
    mutationFn: () => simulateTransaction(customerId, {
      amount: parseFloat(amount),
      category,
      merchant_name: merchant,
      transaction_type: 'DEBIT',
      channel: 'UPI',
    }),
    onSuccess: (data) => {
      setResult(data);
      queryClient.invalidateQueries({ queryKey: ['events'] });
      queryClient.invalidateQueries({ queryKey: ['analytics-overview'] });
      toast.success(`${data.events_detected?.length || 0} events detected`);
    },
    onError: () => toast.error('Simulation failed'),
  });

  const merchantSuggestions: Record<string, string> = {
    MEDICAL: 'Apollo Hospitals',
    JEWELLERY: 'Tanishq Jewellers',
    EDUCATION: 'DPS School Fees',
    TRAVEL: 'MakeMyTrip',
    SALARY: 'Employer Salary Credit',
    RENT: 'Landlord Rent',
    EMI: 'Home Loan EMI',
    RETAIL: 'Amazon India',
  };

  return (
    <motion.div className="modal-overlay"
      initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
      onClick={onClose}
    >
      <motion.div className="modal"
        initial={{ scale: 0.95 }} animate={{ scale: 1 }} exit={{ scale: 0.95 }}
        onClick={e => e.stopPropagation()}
      >
        <div className="modal-header">
          <h3 className="modal-title">Simulate Transaction</h3>
          <button className="btn btn-secondary btn-sm" style={{ padding: '6px 10px', minWidth: 'unset' }} onClick={onClose}>
            <X size={14} />
          </button>
        </div>

        {!result ? (
          <>
            <div className="form-group">
              <label className="form-label">Customer</label>
              <select className="input select" value={customerId} onChange={e => setCustomerId(e.target.value)}>
                <option value="">Select customer...</option>
                {(customers?.items || []).map((c: any) => (
                  <option key={c.id} value={c.id}>{c.name} ({c.segment})</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Transaction Category</label>
              <select className="input select" value={category} onChange={e => {
                setCategory(e.target.value);
                setMerchant(merchantSuggestions[e.target.value] || '');
              }}>
                {['MEDICAL', 'JEWELLERY', 'EDUCATION', 'TRAVEL', 'SALARY', 'RENT', 'EMI', 'RETAIL', 'FOOD', 'OTHER'].map(c => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label className="form-label">Amount (₹)</label>
              <input className="input mono" type="number" value={amount} onChange={e => setAmount(e.target.value)} />
            </div>
            <div className="form-group">
              <label className="form-label">Merchant Name</label>
              <input className="input" value={merchant} onChange={e => setMerchant(e.target.value)} />
            </div>
            <button
              className="btn btn-primary w-full"
              onClick={() => mutation.mutate()}
              disabled={!customerId || mutation.isPending}
              style={{ marginTop: 8 }}
            >
              {mutation.isPending ? <><Loader2 size={14} className="spin" /> Processing...</> : 'Inject Transaction'}
            </button>
          </>
        ) : (
          <div>
            <div className="flex items-center gap-2 mb-4" style={{ color: '#ffffff', fontWeight: 600 }}>
              <CheckCircle2 size={20} />
              <span>Transaction injected successfully</span>
            </div>
            <div className="mb-4">
              <div className="text-sm text-secondary">Transaction ID</div>
              <div className="mono text-sm">{result.transaction_id}</div>
            </div>
            <div className="mb-4">
              <div className="text-sm text-secondary">Features Updated</div>
              <div>{result.features_updated ? '✓ Yes' : '✗ No'}</div>
            </div>
            <div>
              <div className="text-sm text-secondary mb-2">Events Detected ({result.events_detected?.length || 0})</div>
              {(result.events_detected || []).map((evt: any, i: number) => (
                <div key={i} className="flex items-center gap-2 mb-2">
                  <span className={eventBadgeClass(evt.event_type)}>{evt.event_type?.replace(/_/g, ' ')}</span>
                  <span className="mono text-sm">{(evt.confidence * 100).toFixed(1)}%</span>
                </div>
              ))}
              {(!result.events_detected || result.events_detected.length === 0) && (
                <div className="text-sm text-muted">No events above threshold</div>
              )}
            </div>
            <button className="btn btn-secondary w-full mt-4" onClick={onClose}>Close</button>
          </div>
        )}
      </motion.div>
    </motion.div>
  );
}
