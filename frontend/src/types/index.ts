export interface Customer {
  id: string;
  account_number: string;
  name: string;
  phone?: string;
  email?: string;
  date_of_birth?: string;
  account_type: string;
  kyc_status: string;
  segment: 'MASS' | 'PREMIUM' | 'HNI';
  yono_active: boolean;
  whatsapp_opted_in: boolean;
  created_at?: string;
  latest_event_type?: string;
  latest_event_confidence?: number;
  pending_nudges?: number;
  features?: Record<string, number | boolean>;
  life_events?: LifeEvent[];
  nudges?: Nudge[];
  transactions?: Transaction[];
}

export interface Transaction {
  id: string;
  customer_id: string;
  amount: number;
  transaction_type: 'CREDIT' | 'DEBIT';
  category: string;
  merchant_name?: string;
  channel: string;
  balance_after?: number;
  transaction_date?: string;
}

export interface LifeEvent {
  id: string;
  customer_id: string;
  customer_name?: string;
  customer_account?: string;
  customer_segment?: string;
  event_type: EventType;
  confidence_score: number;
  detected_at?: string;
  supporting_signals: any[];
  status: 'DETECTED' | 'ACTIONED' | 'DISMISSED';
  model_version?: string;
  top_features?: FeatureContribution[];
  nudge_status?: string;
}

export interface Nudge {
  id: string;
  customer_id: string;
  customer_name?: string;
  life_event_id?: string;
  event_type?: string;
  product_recommended?: string;
  message_text?: string;
  channel: string;
  status: NudgeStatus;
  sent_at?: string;
  responded_at?: string;
  response_type?: string;
  agent_trace?: AgentTraceNode[];
}

export interface FeatureContribution {
  feature: string;
  label: string;
  value: number;
  shap_value?: number;
  importance?: number;
  direction: 'up' | 'down' | 'positive' | 'negative';
}

export interface AgentTraceNode {
  node: string;
  duration_ms: number;
  status: string;
  input_summary: string;
  output_summary: string;
  details?: Record<string, any>;
}

export interface ModelMetric {
  event_type: string;
  model_version: string;
  precision_score: number;
  recall_score: number;
  f1_score: number;
  training_samples: number;
  trained_at?: string;
  status: 'HEALTHY' | 'NEEDS_RETRAINING' | 'DEGRADED';
}

export interface AnalyticsOverview {
  total_customers: number;
  events_detected_today: number;
  events_detected_7d: number;
  nudges_sent_7d: number;
  nudge_acceptance_rate: number;
  top_events_by_frequency: { event_type: string; count: number }[];
  conversion_by_channel: Record<string, { sent: number; accepted: number; rate: number }>;
  model_performance: Record<string, { f1: number; precision: number; recall: number }>;
}

export interface FunnelStep {
  stage: string;
  count: number;
  percentage: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export type EventType =
  | 'MARRIAGE' | 'NEW_CHILD' | 'JOB_LOSS' | 'HOME_PURCHASE'
  | 'EDUCATION_START' | 'RETIREMENT_APPROACHING' | 'MEDICAL_CRISIS'
  | 'INCOME_SPIKE' | 'DIGITAL_ADOPTION' | 'TRAVEL_PATTERN';

export type NudgeStatus =
  | 'PENDING' | 'SENT' | 'DELIVERED' | 'READ'
  | 'ACCEPTED' | 'REJECTED' | 'OPTED_OUT';

export const EVENT_COLORS: Record<string, string> = {
  MARRIAGE: '#ffffff',
  NEW_CHILD: '#e5e5e5',
  JOB_LOSS: '#a3a3a3',
  HOME_PURCHASE: '#737373',
  EDUCATION_START: '#d4d4d4',
  RETIREMENT_APPROACHING: '#525252',
  MEDICAL_CRISIS: '#a3a3a3',
  INCOME_SPIKE: '#ffffff',
  DIGITAL_ADOPTION: '#e5e5e5',
  TRAVEL_PATTERN: '#737373',
};

export const EVENT_LABELS: Record<string, string> = {
  MARRIAGE: 'Marriage',
  NEW_CHILD: 'New Child',
  JOB_LOSS: 'Job Loss',
  HOME_PURCHASE: 'Home Purchase',
  EDUCATION_START: 'Education Start',
  RETIREMENT_APPROACHING: 'Retirement',
  MEDICAL_CRISIS: 'Medical Crisis',
  INCOME_SPIKE: 'Income Spike',
  DIGITAL_ADOPTION: 'Digital Adoption',
  TRAVEL_PATTERN: 'Travel Pattern',
};
