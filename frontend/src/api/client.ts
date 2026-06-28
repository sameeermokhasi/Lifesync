import axios from 'axios';

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
});

// Customers
export const fetchCustomers = (params: Record<string, any> = {}) =>
  api.get('/customers', { params }).then(r => r.data);

export const fetchCustomer = (id: string) =>
  api.get(`/customers/${id}`).then(r => r.data);

export const simulateTransaction = (customerId: string, data: any) =>
  api.post(`/customers/${customerId}/simulate-transaction`, data).then(r => r.data);

// Events
export const fetchEvents = (params: Record<string, any> = {}) =>
  api.get('/events', { params }).then(r => r.data);

export const actionEvent = (eventId: string) =>
  api.post(`/events/${eventId}/action`).then(r => r.data);

// Nudges
export const fetchNudges = (params: Record<string, any> = {}) =>
  api.get('/nudges', { params }).then(r => r.data);

export const submitNudgeFeedback = (nudgeId: string, data: any) =>
  api.post(`/nudges/${nudgeId}/feedback`, data).then(r => r.data);

// Analytics
export const fetchAnalyticsOverview = () =>
  api.get('/analytics/overview').then(r => r.data);

export const fetchEventTimeline = (days = 30) =>
  api.get('/analytics/event-timeline', { params: { days } }).then(r => r.data);

export const fetchFunnel = () =>
  api.get('/analytics/funnel').then(r => r.data);

// Health
export const fetchHealth = () =>
  axios.get('/health').then(r => r.data);

// Model Metrics
export const fetchModelMetrics = () =>
  api.get('/model-metrics').then(r => r.data);

export default api;
