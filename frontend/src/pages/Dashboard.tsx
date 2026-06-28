import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Play, Lock, Fingerprint, Share2, Wallet, User, Plus, Search, 
  ArrowUpRight, ArrowDownLeft, Bell, ChevronLeft, MoreHorizontal, 
  ShoppingCart, Briefcase, Heart, Film, Check, ArrowRight, Zap,
  Activity, Users, MessageSquare, BarChart3, Brain, Settings, Database, Server, ChevronRight
} from 'lucide-react';
import { useDashboardStore } from '../store/dashboardStore';
import toast from 'react-hot-toast';

export default function Dashboard() {
  const navigate = useNavigate();
  const setSimulateModalOpen = useDashboardStore(s => s.setSimulateModalOpen);

  // Phone 2 view toggle: false = Home/Balance view, true = Tanishq transaction details view
  const [phone2Detail, setPhone2Detail] = useState(false);
  
  // Track Money tabs state (LifeSync event filters)
  const [trackTab, setTrackTab] = useState('Marriage');

  const handleSeedDatabase = () => {
    toast.loading('Resetting PostgreSQL sandbox...', { id: 'db-seed' });
    setTimeout(() => {
      toast.success('PostgreSQL Database re-seeded! (500 customers generated)', { id: 'db-seed' });
    }, 2000);
  };

  return (
    <div style={{ color: 'var(--text-primary)' }}>
      
      {/* ── HERO SECTION WITH MOVEABLE PHONES ── */}
      <div className="pulse-hero">
        <div className="pulse-hero-left">
          <div className="pulse-badge">
            <Zap size={12} style={{ fill: 'currentColor', marginRight: 6 }} />
            <span>LifeSync. Agentic AI Sandbox</span>
          </div>
          
          <h1 className="pulse-title">
            Life Events,<br />Classified.
          </h1>
          
          <p className="pulse-description">
            A proactive engagement workspace for retail banking. Detect customer life events from real-time transaction streams and route contextual product recommendations via multi-agent flows.
          </p>
          
          <div className="pulse-ctas">
            <button className="pulse-btn-lime" onClick={() => navigate('/customers')}>
              Launch Workspace <ArrowRight size={14} />
            </button>
            <button className="pulse-btn-outline" onClick={() => setSimulateModalOpen(true)}>
              <Play size={14} style={{ fill: 'currentColor' }} /> Simulate Txn
            </button>
          </div>

          {/* LifeSync underlying stack branding */}
          <div className="pulse-partners">
            <span className="pulse-partner-logo">SBI CBS</span>
            <span className="pulse-partner-logo" style={{ fontStyle: 'italic' }}>Apache Kafka</span>
            <span className="pulse-partner-logo">LangGraph</span>
          </div>
        </div>

        {/* Right side phones wrapper */}
        <div className="pulse-hero-right">
          <div className="phones-container">
            
            {/* PHONE 1 (LEFT): Analytics View (Now Client Event Diagnostics) */}
            <div className="phone-mockup phone-left">
              <div className="phone-notch"></div>
              
              {/* Status Bar */}
              <div className="phone-status-bar">
                <span>9:41</span>
                <div style={{ display: 'flex', gap: 4 }}>
                  <span style={{ fontSize: 9 }}>📶</span>
                  <span style={{ fontSize: 9 }}>🔋</span>
                </div>
              </div>

              {/* Lime top container */}
              <div className="phone-analytics-top">
                <div className="phone-nav-header">
                  <ChevronLeft size={16} />
                  <span>CLIENT CLASSIFIER</span>
                  <MoreHorizontal size={16} />
                </div>
                
                <div className="phone-tab-group">
                  <button className="phone-tab-btn">Week</button>
                  <button className="phone-tab-btn active">Month</button>
                  <button className="phone-tab-btn">Year</button>
                </div>

                <div className="phone-balance-lbl">Estimated spend score</div>
                <div className="phone-balance-val">₹1,24,426.00</div>

                {/* CSS Bar Chart */}
                <div className="phone-chart-container">
                  <div className="phone-chart-col">
                    <div className="phone-chart-bar-wrap">
                      <div className="phone-chart-bar lime" style={{ height: '65%' }}></div>
                    </div>
                    <span className="phone-chart-label">MON</span>
                  </div>
                  <div className="phone-chart-col">
                    <div className="phone-chart-bar-wrap">
                      <div className="phone-chart-bar lime" style={{ height: '35%' }}></div>
                    </div>
                    <span className="phone-chart-label">TUE</span>
                  </div>
                  <div className="phone-chart-col">
                    <div className="phone-chart-bar-wrap">
                      <div className="phone-chart-bar" style={{ height: '95%' }}></div>
                    </div>
                    <span className="phone-chart-label">WED</span>
                  </div>
                  <div className="phone-chart-col">
                    <div className="phone-chart-bar-wrap">
                      <div className="phone-chart-bar lime" style={{ height: '70%' }}></div>
                    </div>
                    <span className="phone-chart-label">THU</span>
                  </div>
                  <div className="phone-chart-col">
                    <div className="phone-chart-bar-wrap">
                      <div className="phone-chart-bar lime" style={{ height: '80%' }}></div>
                    </div>
                    <span className="phone-chart-label">FRI</span>
                  </div>
                  <div className="phone-chart-col">
                    <div className="phone-chart-bar-wrap">
                      <div className="phone-chart-bar lime" style={{ height: '20%' }}></div>
                    </div>
                    <span className="phone-chart-label">SAT</span>
                  </div>
                  <div className="phone-chart-col">
                    <div className="phone-chart-bar-wrap">
                      <div className="phone-chart-bar lime" style={{ height: '10%' }}></div>
                    </div>
                    <span className="phone-chart-label">SUN</span>
                  </div>
                </div>
              </div>

              {/* Bottom black category list */}
              <div className="phone-analytics-bottom">
                <div className="phone-category-row">
                  <div className="phone-category-left">
                    <div className="phone-category-icon"><ShoppingCart size={14} /></div>
                    <div>
                      <div className="phone-category-name">Jewellery</div>
                      <div className="phone-category-percentage">Marriage Signal</div>
                    </div>
                  </div>
                  <div className="phone-category-right">
                    <div className="phone-category-amount">₹1,50,000</div>
                  </div>
                </div>

                <div className="phone-category-row">
                  <div className="phone-category-left">
                    <div className="phone-category-icon"><Heart size={14} /></div>
                    <div>
                      <div className="phone-category-name">Medical Spikes</div>
                      <div className="phone-category-percentage">New Child / Crisis</div>
                    </div>
                  </div>
                  <div className="phone-category-right">
                    <div className="phone-category-amount">₹60,000</div>
                  </div>
                </div>

                <div className="phone-category-row">
                  <div className="phone-category-left">
                    <div className="phone-category-icon"><Briefcase size={14} /></div>
                    <div>
                      <div className="phone-category-name">Real Estate Transfer</div>
                      <div className="phone-category-percentage">Home Purchase</div>
                    </div>
                  </div>
                  <div className="phone-category-right">
                    <div className="phone-category-amount">₹12,00,000</div>
                  </div>
                </div>

                <div className="phone-category-row">
                  <div className="phone-category-left">
                    <div className="phone-category-icon"><Film size={14} /></div>
                    <div>
                      <div className="phone-category-name">School Transport</div>
                      <div className="phone-category-percentage">Education Start</div>
                    </div>
                  </div>
                  <div className="phone-category-right">
                    <div className="phone-category-amount">₹12,870</div>
                  </div>
                </div>
              </div>

              {/* Navbar */}
              <div className="phone-bottom-navbar">
                <span className="phone-nav-item"><Zap size={16} /></span>
                <span className="phone-nav-item active"><BarChart3 size={16} /></span>
                <span className="phone-nav-item"><Wallet size={16} /></span>
                <span className="phone-nav-item"><User size={16} /></span>
              </div>
            </div>

            {/* PHONE 2 (RIGHT): Interactive Balance & Detail View */}
            <div className="phone-mockup phone-right">
              <div className="phone-notch"></div>
              
              {/* Status Bar */}
              <div className="phone-status-bar">
                <span>9:41</span>
                <div style={{ display: 'flex', gap: 4 }}>
                  <span style={{ fontSize: 9 }}>📶</span>
                  <span style={{ fontSize: 9 }}>🔋</span>
                </div>
              </div>

              {!phone2Detail ? (
                /* Home Balance view */
                <>
                  <div style={{ display: 'flex', justifyContent: 'space-between', padding: '10px 16px 0', color: '#ffffff' }}>
                    <Settings size={16} />
                    <Bell size={16} />
                  </div>

                  <div className="phone-balance-card">
                    <span className="phone-balance-lbl">Checking Balance</span>
                    <span className="phone-balance-val" style={{ color: '#000000', fontSize: '28px' }}>₹83,126.40</span>
                    
                    <div className="phone-card-buttons">
                      <button className="phone-btn-black" onClick={() => setSimulateModalOpen(true)}>Simulate Txn ↗</button>
                      <button className="phone-btn-trans" onClick={() => navigate('/events')}>Refresh Feed</button>
                    </div>
                  </div>

                  {/* Slideable cards deck */}
                  <div className="phone-card-deck">
                    <div className="phone-card-item black">
                      <span style={{ fontSize: 9, opacity: 0.6 }}>SBI SIGNATURE</span>
                      <span style={{ fontSize: 13, fontWeight: 700 }}>₹6,46,167</span>
                      <span style={{ fontSize: 9, opacity: 0.6 }}>*4315</span>
                    </div>
                    <div className="phone-card-item grey">
                      <span style={{ fontSize: 9, opacity: 0.6 }}>SBI YONO PAY</span>
                      <span style={{ fontSize: 13, fontWeight: 700 }}>₹18,509</span>
                      <span style={{ fontSize: 9, opacity: 0.6 }}>*5161</span>
                    </div>
                    <div className="phone-card-item add">
                      <Plus size={16} />
                    </div>
                  </div>

                  <div className="phone-budget-bar">
                    <div className="flex justify-between mb-2">
                      <span style={{ opacity: 0.7 }}>Monthly budget</span>
                      <span style={{ color: '#cbff00' }}>₹12,195.70 left</span>
                    </div>
                    <div style={{ height: 4, background: 'rgba(255,255,255,0.06)', borderRadius: 2, overflow: 'hidden' }}>
                      <div style={{ width: '68%', height: '100%', background: '#cbff00' }}></div>
                    </div>
                  </div>

                  {/* Transactions list */}
                  <div className="phone-tx-list">
                    <div className="phone-tx-row" onClick={() => setPhone2Detail(true)}>
                      <div className="phone-category-left">
                        <div className="phone-category-icon" style={{ background: '#ffffff', color: '#000000', fontWeight: 'bold' }}>T</div>
                        <div>
                          <div className="phone-category-name" style={{ fontSize: 11 }}>Tanishq</div>
                          <div style={{ fontSize: 8, color: 'var(--text-muted)' }}>Jewellery Purchase</div>
                        </div>
                      </div>
                      <div style={{ textAlign: 'right' }}>
                        <div style={{ fontSize: 11, fontWeight: 700, color: '#ffffff' }}>-₹1,50,000</div>
                        <div style={{ fontSize: 8, color: 'var(--text-muted)' }}>6:41 PM</div>
                      </div>
                    </div>

                    <div className="phone-tx-row">
                      <div className="phone-category-left">
                        <div className="phone-category-icon" style={{ background: 'rgba(255,255,255,0.03)' }}>CH</div>
                        <div>
                          <div className="phone-category-name" style={{ fontSize: 11 }}>Cloudnine Hospital</div>
                          <div style={{ fontSize: 8, color: 'var(--text-muted)' }}>Medical Spike</div>
                        </div>
                      </div>
                      <div style={{ textAlign: 'right' }}>
                        <div style={{ fontSize: 11, fontWeight: 700, color: '#cbff00' }}>-₹60,000</div>
                        <div style={{ fontSize: 8, color: 'var(--text-muted)' }}>4:17 PM</div>
                      </div>
                    </div>

                    <div className="phone-tx-row">
                      <div className="phone-category-left">
                        <div className="phone-category-icon"><Briefcase size={10} /></div>
                        <div>
                          <div className="phone-category-name" style={{ fontSize: 11 }}>DLF Builders</div>
                          <div style={{ fontSize: 8, color: 'var(--text-muted)' }}>Property Transfer</div>
                        </div>
                      </div>
                      <div style={{ textAlign: 'right' }}>
                        <div style={{ fontSize: 11, fontWeight: 700, color: '#ffffff' }}>-₹12,00,000</div>
                        <div style={{ fontSize: 8, color: 'var(--text-muted)' }}>2:32 PM</div>
                      </div>
                    </div>
                  </div>

                  <div className="phone-bottom-navbar">
                    <span className="phone-nav-item active"><Zap size={16} /></span>
                    <span className="phone-nav-item"><BarChart3 size={16} /></span>
                    <span className="phone-nav-item"><Wallet size={16} /></span>
                    <span className="phone-nav-item"><User size={16} /></span>
                  </div>
                </>
              ) : (
                /* Interactive Transaction detail view */
                <div className="phone-detail-view">
                  <div className="phone-detail-header">
                    <button style={{ background: 'none', border: 'none', color: '#ffffff', cursor: 'pointer' }} onClick={() => setPhone2Detail(false)}>
                      <ChevronLeft size={16} />
                    </button>
                    <span style={{ fontSize: 11, fontWeight: 700, letterSpacing: '0.05em' }}>CLASSIFIED EVENT</span>
                    <MoreHorizontal size={16} />
                  </div>

                  <div className="phone-detail-body">
                    <div className="phone-detail-logo">T</div>
                    <div className="phone-detail-amount">-₹1,50,000</div>
                    <div className="phone-detail-merchant">Tanishq Jewellers</div>
                    <span className="phone-detail-tag">Marriage Event</span>

                    <div className="phone-detail-card">
                      <div className="phone-detail-status">
                        <span style={{ opacity: 0.6 }}>Status</span>
                        <span style={{ color: '#cbff00' }}>Detected ✓</span>
                      </div>

                      {/* Map Drawing */}
                      <div className="phone-detail-map">
                        <svg className="phone-detail-map-svg" viewBox="0 0 100 100" preserveAspectRatio="none">
                          <path d="M 0 20 L 100 80 M 30 0 L 80 100 M 0 50 L 100 50" stroke="rgba(255,255,255,0.06)" strokeWidth="1.5" fill="none" />
                        </svg>
                        <div className="phone-detail-map-pointer">📍</div>
                      </div>

                      <div className="phone-detail-location">TANISHQ JEWELLERS CP</div>
                      <div className="phone-detail-address">Connaught Place, New Delhi, India</div>
                    </div>

                    <div className="phone-detail-actions">
                      <div className="phone-action-btn" onClick={() => navigate('/nudges')}><Share2 size={12} /> Run Agent Trace</div>
                      <div className="phone-action-btn" onClick={() => navigate('/nudges')}><Plus size={12} /> Send WhatsApp</div>
                    </div>
                  </div>
                </div>
              )}
            </div>

          </div>
        </div>
      </div>

      {/* ── MIDDLE GRID SECTION (Safe Haven & Track Easily) ── */}
      <div className="pulse-bottom-grid">
        
        {/* Safe Haven Card (Now Core Infrastructure specs) */}
        <div className="pulse-bottom-card">
          <div>
            <h2 className="pulse-card-title">LifeSync Secure<br />Orchestrator.</h2>
            
            <div className="pulse-feature-item">
              <div className="pulse-feature-icon"><Lock size={18} /></div>
              <div>
                <h4 className="pulse-feature-title">XGBoost Event Classification</h4>
                <p className="pulse-feature-desc">Real-time behavioral feature engineering scores incoming client data into 10 key life event segments.</p>
              </div>
            </div>

            <div className="pulse-feature-item">
              <div className="pulse-feature-icon"><Fingerprint size={18} /></div>
              <div>
                <h4 className="pulse-feature-title">LangGraph Agent Routing</h4>
                <p className="pulse-feature-desc">Multi-agent graphs evaluate product suitability eligibility thresholds, regulatory compliance, and delivery channels.</p>
              </div>
            </div>
          </div>
        </div>

        {/* Track Easily Card (Now Diagnostics) */}
        <div className="pulse-bottom-card">
          <div>
            <h2 className="pulse-card-title">Behavioral Event<br />Analytics.</h2>
            
            <div className="filter-pills mb-6">
              {['Marriage', 'New Child', 'Home Purchase', 'Job Loss'].map(tab => (
                <button 
                  key={tab} 
                  className={`filter-pill ${trackTab === tab ? 'active' : ''}`}
                  onClick={() => setTrackTab(tab)}
                  style={{ borderRadius: '10px' }}
                >
                  {tab}
                </button>
              ))}
            </div>

            {/* Custom SVG Half Donut Chart */}
            <div className="pulse-gauge-container">
              <svg className="pulse-gauge-svg" viewBox="0 0 100 50">
                {/* Background track arc */}
                <path d="M 10 50 A 40 40 0 0 1 90 50" fill="none" stroke="rgba(255,255,255,0.04)" strokeWidth="12" strokeLinecap="round" />
                {/* Green segment (other) */}
                <path d="M 10 50 A 40 40 0 0 1 45 13" fill="none" stroke="#124a12" strokeWidth="12" strokeLinecap="round" />
                {/* White segment (glossary) */}
                <path d="M 45 13 A 40 40 0 0 1 70 18" fill="none" stroke="#ffffff" strokeWidth="12" strokeLinecap="round" />
                {/* Lime segment (shopping) */}
                <path d="M 70 18 A 40 40 0 0 1 90 50" fill="none" stroke="#cbff00" strokeWidth="12" strokeLinecap="round" />
              </svg>
              
              <div style={{ display: 'flex', gap: 12, marginTop: 15, fontSize: 10, color: 'var(--text-secondary)' }}>
                <span className="flex items-center gap-1"><span style={{ width: 6, height: 6, background: '#124a12', borderRadius: '50%' }}></span> Marriage</span>
                <span className="flex items-center gap-1"><span style={{ width: 6, height: 6, background: '#ffffff', borderRadius: '50%' }}></span> New Child</span>
                <span className="flex items-center gap-1"><span style={{ width: 6, height: 6, background: '#cbff00', borderRadius: '50%' }}></span> Home Purchase</span>
              </div>
            </div>
          </div>
        </div>

      </div>

      {/* ── SANDBOX MAIN PAGES CATALOG GRID ── */}
      <div style={{ padding: '60px 0 40px', borderTop: '1px solid var(--border)' }}>
        <div style={{ textAlign: 'center', marginBottom: 'var(--space-8)' }}>
          <h2 style={{ fontSize: '32px', letterSpacing: '-0.03em', marginBottom: 8, color: '#ffffff' }}>Active Sandbox Modules</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '14px' }}>Click any module below to launch the active sandbox workspace.</p>
        </div>

        <div className="grid-3">
          {/* Module 1: Live Event Feed */}
          <div className="card flex flex-col justify-between" style={{ padding: 'var(--space-5)', height: '260px', cursor: 'pointer' }} onClick={() => navigate('/events')}>
            <div>
              <div className="flex items-center gap-2 mb-2" style={{ color: '#ffffff' }}>
                <Activity size={16} />
                <h4 style={{ margin: 0, fontSize: 16 }}>Live Feed Portal</h4>
              </div>
              <p style={{ fontSize: '16px', color: 'var(--text-secondary)' }}>Observe classified customer events streaming from transaction ledgers via WebSockets.</p>
            </div>
            <div className="flex justify-between items-center text-xs text-muted" style={{ borderTop: '1px solid var(--border)', paddingTop: 12 }}>
              <span>Launch event stream</span>
              <ChevronRight size={14} />
            </div>
          </div>

          {/* Module 2: Customers Workspace */}
          <div className="card flex flex-col justify-between" style={{ padding: 'var(--space-5)', height: '260px', cursor: 'pointer' }} onClick={() => navigate('/customers')}>
            <div>
              <div className="flex items-center gap-2 mb-2" style={{ color: '#ffffff' }}>
                <Users size={16} />
                <h4 style={{ margin: 0, fontSize: 16 }}>Customer Workspace</h4>
              </div>
              <p style={{ fontSize: '16px', color: 'var(--text-secondary)' }}>Access customer CRM profiles, transaction histories, feature scoring vector models, and trigger simulator injections.</p>
            </div>
            <div className="flex justify-between items-center text-xs text-muted" style={{ borderTop: '1px solid var(--border)', paddingTop: 12 }}>
              <span>Open customer catalog</span>
              <ChevronRight size={14} />
            </div>
          </div>

          {/* Module 3: Campaigns Hub */}
          <div className="card flex flex-col justify-between" style={{ padding: 'var(--space-5)', height: '260px', cursor: 'pointer' }} onClick={() => navigate('/nudges')}>
            <div>
              <div className="flex items-center gap-2 mb-2" style={{ color: '#ffffff' }}>
                <MessageSquare size={16} />
                <h4 style={{ margin: 0, fontSize: 16 }}>Campaigns Hub</h4>
              </div>
              <p style={{ fontSize: '16px', color: 'var(--text-secondary)' }}>Inspect personalized SMS/WhatsApp bubble previews, YONO pushes, and trace LangGraph executing node statuses.</p>
            </div>
            <div className="flex justify-between items-center text-xs text-muted" style={{ borderTop: '1px solid var(--border)', paddingTop: 12 }}>
              <span>Configure campaigns</span>
              <ChevronRight size={14} />
            </div>
          </div>

          {/* Module 4: Performance Analytics */}
          <div className="card flex flex-col justify-between" style={{ padding: 'var(--space-5)', height: '260px', cursor: 'pointer' }} onClick={() => navigate('/analytics')}>
            <div>
              <div className="flex items-center gap-2 mb-2" style={{ color: '#ffffff' }}>
                <BarChart3 size={16} />
                <h4 style={{ margin: 0, fontSize: 16 }}>Performance Analytics</h4>
              </div>
              <p style={{ fontSize: '16px', color: 'var(--text-secondary)' }}>Track conversion rates, channel performance stats, and daily timeline event trends inside a monochrome chart viewer.</p>
            </div>
            <div className="flex justify-between items-center text-xs text-muted" style={{ borderTop: '1px solid var(--border)', paddingTop: 12 }}>
              <span>View chart logs</span>
              <ChevronRight size={14} />
            </div>
          </div>

          {/* Module 5: ML Models Tuning */}
          <div className="card flex flex-col justify-between" style={{ padding: 'var(--space-5)', height: '260px', cursor: 'pointer' }} onClick={() => navigate('/models')}>
            <div>
              <div className="flex items-center gap-2 mb-2" style={{ color: '#ffffff' }}>
                <Brain size={16} />
                <h4 style={{ margin: 0, fontSize: 16 }}>ML Model Engine</h4>
              </div>
              <p style={{ fontSize: '16px', color: 'var(--text-secondary)' }}>Review XGBoost F1 metrics, retrain models asynchronously, and view global feature contribution weightings.</p>
            </div>
            <div className="flex justify-between items-center text-xs text-muted" style={{ borderTop: '1px solid var(--border)', paddingTop: 12 }}>
              <span>Inspect XGBoost trees</span>
              <ChevronRight size={14} />
            </div>
          </div>

          {/* Module 6: System Configuration */}
          <div className="card flex flex-col justify-between" style={{ padding: 'var(--space-5)', height: '260px', cursor: 'pointer' }} onClick={() => navigate('/settings')}>
            <div>
              <div className="flex items-center gap-2 mb-2" style={{ color: '#ffffff' }}>
                <Settings size={16} />
                <h4 style={{ margin: 0, fontSize: 16 }}>System Config</h4>
              </div>
              <p style={{ fontSize: '16px', color: 'var(--text-secondary)' }}>Monitor connectivity states (FastAPI, Redis, PostgreSQL) and configure confidence scoring range triggers.</p>
            </div>
            <div className="flex justify-between items-center text-xs text-muted" style={{ borderTop: '1px solid var(--border)', paddingTop: 12 }}>
              <span>Adjust config limits</span>
              <ChevronRight size={14} />
            </div>
          </div>
        </div>
      </div>

      {/* ── SANDBOX ARCHITECTURE / RESET CARD ── */}
      <div className="card-figma">
        <div>
          <div className="flex items-center gap-2 mb-3" style={{ color: '#ffffff' }}>
            <Server size={18} />
            <span style={{ fontSize: 20, fontWeight: 700 }}>Sandbox Architecture Active</span>
          </div>
          <p style={{ color: 'var(--text-secondary)', fontSize: '16px', lineHeight: '1.6', margin: 0 }}>
            LifeSync runs in a local workspace utilizing synthetic generators, PostgreSQL tables, FastAPI endpoints, and parallel model threads. Click to clear current tables and re-seed 500 customers and 12,000 transaction rows.
          </p>
        </div>
        <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
          <button className="btn btn-primary" onClick={handleSeedDatabase}>
            <Database size={14} /> Reset & Seed Sandbox DB
          </button>
        </div>
      </div>

      {/* ── PREMIUM MONOCHROME FOOTER ── */}
      <footer className="footer-wrapper">
        <div className="footer-grid">
          <div className="footer-col">
            <div className="footer-logo-title">LifeSync.</div>
            <p style={{ fontSize: 15, color: 'var(--text-secondary)', lineHeight: 1.55 }}>
              Proactive banking engagement platform, powered by XGBoost parallel classifiers and LangGraph state orchestration.
            </p>
          </div>
          <div className="footer-col">
            <div className="footer-title">Platform Hubs</div>
            <a href="#" className="footer-link" onClick={(e) => { e.preventDefault(); navigate('/'); }}>Overview</a>
            <a href="#" className="footer-link" onClick={(e) => { e.preventDefault(); navigate('/events'); }}>Live Feed</a>
            <a href="#" className="footer-link" onClick={(e) => { e.preventDefault(); navigate('/customers'); }}>Customers Portal</a>
          </div>
          <div className="footer-col">
            <div className="footer-title">Engine spec</div>
            <a href="#" className="footer-link" onClick={(e) => { e.preventDefault(); navigate('/nudges'); }}>Campaigns Hub</a>
            <a href="#" className="footer-link" onClick={(e) => { e.preventDefault(); navigate('/analytics'); }}>Analytics Center</a>
            <a href="#" className="footer-link" onClick={(e) => { e.preventDefault(); navigate('/models'); }}>ML Classifiers</a>
          </div>
          <div className="footer-col">
            <div className="footer-title">Developer Sandbox</div>
            <p style={{ fontSize: 15, color: 'var(--text-secondary)' }}>Subscribe to developer telemetry logs and SDK beta alerts.</p>
            <div className="footer-form">
              <input type="email" placeholder="name@domain.com" className="footer-input" />
              <button className="btn btn-primary" style={{ padding: '8px 12px', fontSize: 13, minWidth: 'unset', borderRadius: 6 }} onClick={() => toast.success('Telemetry subscription active!')}>Join</button>
            </div>
          </div>
        </div>
        <div className="footer-bottom">
          <span>&copy; {new Date().getFullYear()} LifeSync Corporation. All rights reserved. SBI sandbox environment v1.0.</span>
          <div className="flex gap-4">
            <a href="#" className="footer-link" onClick={e => e.preventDefault()}>Terms</a>
            <a href="#" className="footer-link" onClick={e => e.preventDefault()}>Privacy Policy</a>
            <a href="#" className="footer-link" onClick={e => e.preventDefault()}>Developer Console</a>
          </div>
        </div>
      </footer>

    </div>
  );
}
