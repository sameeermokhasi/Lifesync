import { formatDistanceToNow } from 'date-fns';

export function timeAgo(dateStr?: string | null): string {
  if (!dateStr) return '—';
  try {
    return formatDistanceToNow(new Date(dateStr), { addSuffix: true });
  } catch {
    return '—';
  }
}

export function maskAccount(account?: string): string {
  if (!account) return '——';
  return `XXXX${account.slice(-4)}`;
}

export function formatCurrency(amount?: number): string {
  if (amount === undefined || amount === null) return '₹0';
  return `₹${amount.toLocaleString('en-IN', { maximumFractionDigits: 0 })}`;
}

export function formatPercent(value?: number): string {
  if (value === undefined || value === null) return '0%';
  return `${value.toFixed(1)}%`;
}

export function eventBadgeClass(eventType: string): string {
  return `badge ${eventType.toLowerCase().replace(/_/g, '-')}`;
}

export function segmentBadgeClass(segment: string): string {
  return `badge segment-${segment.toLowerCase()}`;
}

export function nudgeStatusChipClass(status: string): string {
  return `chip ${status.toLowerCase().replace(/_/g, '-')}`;
}

export function confidenceLevel(score: number): 'high' | 'medium' | 'low' {
  if (score >= 0.80) return 'high';
  if (score >= 0.70) return 'medium';
  return 'low';
}

export function humanizeFeatureName(name: string): string {
  const map: Record<string, string> = {
    salary_active: 'Salary Active',
    salary_gap_days: 'Days Since Last Salary',
    medical_spend_30d: 'Medical Spend (30d)',
    medical_spike_detected: 'Medical Spike Detected',
    hospital_visits_30d: 'Hospital Visits (30d)',
    education_spend_30d: 'Education Spend (30d)',
    jewellery_spend_90d: 'Jewellery Spend (90d)',
    large_jewellery_purchase: 'Large Jewellery Purchase',
    new_joint_payee_detected: 'New Joint Payee',
    hotel_travel_spike: 'Hotel/Travel Spike',
    rental_payment_stopped: 'Rental Stopped',
    large_real_estate_transfer: 'Large Real Estate Transfer',
    new_emi_detected: 'New EMI Detected',
    emi_to_income_ratio: 'EMI-to-Income Ratio',
    income_spike: 'Income Spike',
    income_drop: 'Income Drop',
    upi_frequency_30d: 'UPI Frequency (30d)',
    avg_monthly_spend: 'Avg Monthly Spend',
  };
  return map[name] || name.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}
