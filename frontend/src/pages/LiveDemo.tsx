import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Send, User, Phone, MessageSquare, CheckCircle,
  Loader2, Sparkles, ArrowRight, ChevronDown, Copy, ExternalLink,
  Heart, Baby, Briefcase, Home, GraduationCap, Activity,
  TrendingUp, Smartphone, Plane, Clock, Mail, Share2
} from 'lucide-react';

const EVENT_OPTIONS = [
  { value: 'MARRIAGE', label: 'Marriage', emoji: '💍', color: '#ff6b9d', product: 'SBI Life Smart Humsafar' },
  { value: 'NEW_CHILD', label: 'New Child', emoji: '👶', color: '#a78bfa', product: 'SBI Life Smart Scholar' },
  { value: 'JOB_LOSS', label: 'Job Transition', emoji: '💼', color: '#f59e0b', product: 'SBI Personal Loan' },
  { value: 'HOME_PURCHASE', label: 'Home Purchase', emoji: '🏡', color: '#34d399', product: 'SBI Home Loan MaxGain' },
  { value: 'EDUCATION_START', label: 'Education Start', emoji: '🎓', color: '#60a5fa', product: 'SBI Scholar Loan' },
  { value: 'MEDICAL_CRISIS', label: 'Medical Need', emoji: '🏥', color: '#f87171', product: 'SBI Health Insurance' },
  { value: 'INCOME_SPIKE', label: 'Income Growth', emoji: '📈', color: '#4ade80', product: 'SBI Wealth FD' },
  { value: 'DIGITAL_ADOPTION', label: 'Digital Adoption', emoji: '📱', color: '#818cf8', product: 'YONO Premium' },
  { value: 'TRAVEL_PATTERN', label: 'Travel Pattern', emoji: '✈️', color: '#38bdf8', product: 'SBI Travel Card' },
];

const MESSAGE_TEMPLATES: Record<string, (name: string, product: string) => string> = {
  MARRIAGE: (name, product) =>
    `Hi *${name}*! 🎉\n\nCongratulations on this exciting milestone! We noticed you're preparing for something special.\n\n💍 Our *${product}* could be perfect for you:\n✅ Competitive rates\n✅ Flexible terms\n✅ Quick approval\n\nReply *YES* to learn more or visit your nearest SBI branch.\n\n_Reply STOP to opt out_`,
  NEW_CHILD: (name, product) =>
    `Hi *${name}*! 👶\n\nWhat a wonderful time for your family! It looks like there's a new member on the way.\n\n🎓 *${product}* can help secure their future:\n✅ Tax benefits\n✅ Guaranteed returns\n✅ Flexible premium\n\nReply *YES* to explore or visit your nearest branch.\n\n_Reply STOP to opt out_`,
  JOB_LOSS: (name, product) =>
    `Hi *${name}*,\n\nWe understand that transitions can be challenging. We're here to support you. 🤝\n\n💰 *${product}* offers:\n✅ Quick access to funds\n✅ Minimal documentation\n✅ Flexible repayment\n\nReply *YES* to explore your options.\n\n_Reply STOP to opt out_`,
  HOME_PURCHASE: (name, product) =>
    `Hi *${name}*! 🏡\n\nCongratulations on your new home! What an exciting milestone!\n\n🏠 *${product}* offers:\n✅ Lowest interest rates\n✅ Up to 30 year tenure\n✅ MaxGain savings\n\nReply *YES* to get started.\n\n_Reply STOP to opt out_`,
  EDUCATION_START: (name, product) =>
    `Hi *${name}*! 🎓\n\nEducation is the best investment! We noticed some academic planning.\n\n📚 *${product}* offers:\n✅ Low interest rates\n✅ Moratorium during studies\n✅ Cover tuition + living expenses\n\nReply *YES* to explore.\n\n_Reply STOP to opt out_`,
  MEDICAL_CRISIS: (name, product) =>
    `Hi *${name}*,\n\nHealth comes first. We want to make sure finances don't add to your concerns. 🏥\n\n💊 *${product}* offers:\n✅ Quick disbursement\n✅ Minimal documentation\n✅ Flexible repayment\n\nReply *YES* to explore options.\n\n_Reply STOP to opt out_`,
  INCOME_SPIKE: (name, product) =>
    `Hi *${name}*! 📈\n\nGreat to see things going well! This could be a great time to grow your wealth.\n\n💰 *${product}* offers:\n✅ Excellent returns\n✅ Systematic investment\n✅ Tax benefits\n\nReply *YES* to explore.\n\n_Reply STOP to opt out_`,
  DIGITAL_ADOPTION: (name, product) =>
    `Hi *${name}*! 📱\n\nWe love your enthusiasm for digital banking!\n\n🚀 *${product}* unlocks:\n✅ Premium features\n✅ Better rewards\n✅ Priority support\n\nReply *YES* to upgrade.\n\n_Reply STOP to opt out_`,
  TRAVEL_PATTERN: (name, product) =>
    `Hi *${name}*! ✈️\n\nLove seeing your travel adventures! We have something for your next trip.\n\n🌍 *${product}* offers:\n✅ Zero forex markup\n✅ Worldwide acceptance\n✅ Travel insurance included\n\nReply *YES* to explore.\n\n_Reply STOP to opt out_`,
};

type DeliveryMethod = 'whatsapp' | 'telegram' | 'email';

export default function LiveDemo() {
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [telegramChatId, setTelegramChatId] = useState('');
  const [telegramBotToken, setTelegramBotToken] = useState('');
  const [selectedEvent, setSelectedEvent] = useState('');
  const [step, setStep] = useState(1);
  const [sending, setSending] = useState(false);
  const [sent, setSent] = useState(false);
  const [sentMethod, setSentMethod] = useState<DeliveryMethod>('whatsapp');
  const [copied, setCopied] = useState(false);
  const [deliveryMethod, setDeliveryMethod] = useState<DeliveryMethod>('whatsapp');
  const [showTelegramSetup, setShowTelegramSetup] = useState(false);

  const selectedEventObj = EVENT_OPTIONS.find(e => e.value === selectedEvent);
  const generatedMessage = selectedEvent && name
    ? MESSAGE_TEMPLATES[selectedEvent]?.(name, selectedEventObj?.product || 'SBI Product') || ''
    : '';

  const plainMessage = generatedMessage
    .replace(/\*/g, '')
    .replace(/_/g, '');

  const canProceedStep1 = name.trim().length >= 2;
  const canProceedStep3 = selectedEvent !== '';

  const handleCopy = () => {
    navigator.clipboard.writeText(plainMessage);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Clean phone number helper
  const getCleanPhone = () => {
    let p = phone.replace(/[\s\-\(\)]/g, '');
    if (!p.startsWith('+')) {
      if (p.startsWith('91') && p.length === 12) p = '+' + p;
      else if (p.length === 10) p = '+91' + p;
      else p = '+91' + p;
    }
    return p;
  };

  // Method 1: WhatsApp wa.me deep link (ZERO SETUP)
  const handleWhatsAppSend = () => {
    const cleanPhone = getCleanPhone().replace('+', '');
    const encoded = encodeURIComponent(plainMessage);
    window.open(`https://wa.me/${cleanPhone}?text=${encoded}`, '_blank');
    setSent(true);
    setSentMethod('whatsapp');
  };

  // Method 2: Send to self on WhatsApp (no phone number needed)
  const handleWhatsAppSendSelf = () => {
    const encoded = encodeURIComponent(plainMessage);
    window.open(`https://wa.me/?text=${encoded}`, '_blank');
    setSent(true);
    setSentMethod('whatsapp');
  };

  // Method 3: Telegram Bot (fully automated)
  const handleTelegramSend = async () => {
    if (!telegramBotToken || !telegramChatId) return;
    setSending(true);
    try {
      const resp = await fetch(`https://api.telegram.org/bot${telegramBotToken.trim()}/sendMessage`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chat_id: telegramChatId.trim(),
          text: plainMessage,
          parse_mode: 'Markdown',
        }),
      });
      const data = await resp.json();
      if (data.ok) {
        setSent(true);
        setSentMethod('telegram');
      } else {
        alert(`Telegram error: ${data.description || 'Unknown error'}. Check your bot token and chat ID.`);
      }
    } catch (err: any) {
      alert(`Failed to send: ${err.message}`);
    } finally {
      setSending(false);
    }
  };

  // Method 4: Email (mailto link)
  const handleEmailSend = () => {
    const subject = encodeURIComponent(
      `SBI LifeSync: ${selectedEventObj?.emoji} ${selectedEventObj?.label} — Personalized Offer for ${name}`
    );
    const body = encodeURIComponent(plainMessage);
    const mailto = email
      ? `mailto:${email}?subject=${subject}&body=${body}`
      : `mailto:?subject=${subject}&body=${body}`;
    window.open(mailto, '_blank');
    setSent(true);
    setSentMethod('email');
  };

  const handleReset = () => {
    setStep(1);
    setSent(false);
    setSelectedEvent('');
  };

  return (
    <div style={{ padding: '0', minHeight: '100vh' }}>
      {/* Hero Header */}
      <div style={{
        background: 'linear-gradient(135deg, rgba(203,255,0,0.06) 0%, rgba(255,255,255,0.02) 100%)',
        border: '1px solid var(--border)',
        borderRadius: '16px',
        padding: '40px',
        marginBottom: '32px',
        position: 'relative',
        overflow: 'hidden',
      }}>
        <div style={{
          position: 'absolute', top: 0, right: 0, width: '300px', height: '300px',
          background: 'radial-gradient(circle, rgba(203,255,0,0.08) 0%, transparent 70%)',
          pointerEvents: 'none',
        }} />
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '12px' }}>
          <Sparkles size={28} style={{ color: '#cbff00' }} />
          <h1 style={{ fontSize: '32px', fontWeight: 800, color: '#fff', margin: 0, letterSpacing: '-0.03em' }}>
            Live Demo
          </h1>
        </div>
        <p style={{ fontSize: '18px', color: 'var(--text-secondary)', margin: 0, maxWidth: '700px', lineHeight: 1.6 }}>
          Experience LifeSync in action — enter your details, pick a life event, and receive a
          <span style={{ color: '#cbff00', fontWeight: 600 }}> real personalized message </span>
          on WhatsApp, Telegram, or Email — instantly. No API keys required.
        </p>
      </div>

      {/* Success State */}
      {sent ? (
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          style={{
            background: 'rgba(52,211,153,0.06)',
            border: '1px solid rgba(52,211,153,0.25)',
            borderRadius: '16px',
            padding: '60px',
            textAlign: 'center',
          }}
        >
          <CheckCircle size={64} style={{ color: '#34d399', marginBottom: '20px' }} />
          <h2 style={{ fontSize: '28px', fontWeight: 800, color: '#fff', marginBottom: '12px' }}>
            {sentMethod === 'whatsapp' ? 'WhatsApp Opened! 🎉' :
             sentMethod === 'telegram' ? 'Message Sent on Telegram! 🎉' :
             'Email Composed! 🎉'}
          </h2>
          <p style={{ fontSize: '18px', color: 'var(--text-secondary)', marginBottom: '8px' }}>
            {sentMethod === 'whatsapp'
              ? 'WhatsApp should be open with your personalized message. Just tap "Send"!'
              : sentMethod === 'telegram'
              ? 'Check your Telegram — the personalized message has been delivered.'
              : 'Your email client should be open with the personalized message. Just hit Send!'}
          </p>
          <p style={{ fontSize: '14px', color: 'var(--text-muted)', marginBottom: '32px' }}>
            Event: {selectedEventObj?.emoji} {selectedEventObj?.label} • Product: {selectedEventObj?.product}
          </p>
          <button
            onClick={handleReset}
            style={{
              padding: '14px 32px', borderRadius: '12px', fontSize: '16px', fontWeight: 700,
              background: 'rgba(203,255,0,0.1)', color: '#cbff00', border: '1px solid rgba(203,255,0,0.3)',
              cursor: 'pointer',
            }}
          >
            Try Another Event
          </button>
        </motion.div>
      ) : (
        /* Main Form */
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '32px' }}>
          {/* Left — Input Form */}
          <div>
            {/* Step 1: Your Details */}
            <div
              style={{
                background: 'var(--card-bg)', border: '1px solid var(--border)', borderRadius: '16px',
                padding: '32px', marginBottom: '24px',
                borderColor: step === 1 ? 'rgba(203,255,0,0.3)' : 'var(--border)',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
                <div style={{
                  width: '32px', height: '32px', borderRadius: '50%',
                  background: step >= 1 ? 'rgba(203,255,0,0.15)' : 'rgba(255,255,255,0.05)',
                  color: step >= 1 ? '#cbff00' : 'var(--text-muted)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontWeight: 800, fontSize: '14px',
                }}>
                  {step > 1 ? <CheckCircle size={16} /> : '1'}
                </div>
                <h3 style={{ fontSize: '18px', fontWeight: 700, color: '#fff', margin: 0 }}>Your Details</h3>
              </div>

              <div style={{ marginBottom: '18px' }}>
                <label style={{ fontSize: '13px', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '8px' }}>
                  Your Name *
                </label>
                <div style={{ position: 'relative' }}>
                  <User size={16} style={{ position: 'absolute', left: '14px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                  <input
                    type="text"
                    value={name}
                    onChange={e => setName(e.target.value)}
                    placeholder="Enter your full name"
                    style={{
                      width: '100%', padding: '14px 14px 14px 42px', borderRadius: '10px', fontSize: '16px',
                      background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border)', color: '#fff',
                      outline: 'none', boxSizing: 'border-box',
                    }}
                  />
                </div>
              </div>

              <div style={{ marginBottom: '18px' }}>
                <label style={{ fontSize: '13px', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '8px' }}>
                  WhatsApp Number (optional — for WhatsApp delivery)
                </label>
                <div style={{ position: 'relative' }}>
                  <Phone size={16} style={{ position: 'absolute', left: '14px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                  <input
                    type="tel"
                    value={phone}
                    onChange={e => setPhone(e.target.value)}
                    placeholder="+91 98765 43210"
                    style={{
                      width: '100%', padding: '14px 14px 14px 42px', borderRadius: '10px', fontSize: '16px',
                      background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border)', color: '#fff',
                      outline: 'none', boxSizing: 'border-box',
                    }}
                  />
                </div>
              </div>

              <div style={{ marginBottom: '18px' }}>
                <label style={{ fontSize: '13px', color: 'var(--text-secondary)', fontWeight: 600, display: 'block', marginBottom: '8px' }}>
                  Email (optional — for Email delivery)
                </label>
                <div style={{ position: 'relative' }}>
                  <Mail size={16} style={{ position: 'absolute', left: '14px', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                  <input
                    type="email"
                    value={email}
                    onChange={e => setEmail(e.target.value)}
                    placeholder="your.email@gmail.com"
                    style={{
                      width: '100%', padding: '14px 14px 14px 42px', borderRadius: '10px', fontSize: '16px',
                      background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border)', color: '#fff',
                      outline: 'none', boxSizing: 'border-box',
                    }}
                  />
                </div>
              </div>

              {step === 1 && (
                <button
                  onClick={() => canProceedStep1 && setStep(2)}
                  disabled={!canProceedStep1}
                  style={{
                    width: '100%', padding: '14px', borderRadius: '10px', fontSize: '15px', fontWeight: 700,
                    marginTop: '8px', cursor: canProceedStep1 ? 'pointer' : 'not-allowed',
                    background: canProceedStep1 ? 'rgba(203,255,0,0.12)' : 'rgba(255,255,255,0.03)',
                    color: canProceedStep1 ? '#cbff00' : 'var(--text-muted)',
                    border: `1px solid ${canProceedStep1 ? 'rgba(203,255,0,0.3)' : 'var(--border)'}`,
                    display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px',
                  }}
                >
                  Continue <ArrowRight size={16} />
                </button>
              )}
            </div>

            {/* Step 2: Select Life Event */}
            {step >= 2 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                style={{
                  background: 'var(--card-bg)', border: '1px solid var(--border)', borderRadius: '16px',
                  padding: '32px', marginBottom: '24px',
                  borderColor: step === 2 ? 'rgba(203,255,0,0.3)' : 'var(--border)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
                  <div style={{
                    width: '32px', height: '32px', borderRadius: '50%',
                    background: 'rgba(203,255,0,0.15)', color: '#cbff00',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    fontWeight: 800, fontSize: '14px',
                  }}>
                    {step > 2 ? <CheckCircle size={16} /> : '2'}
                  </div>
                  <h3 style={{ fontSize: '18px', fontWeight: 700, color: '#fff', margin: 0 }}>Select Life Event</h3>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '10px' }}>
                  {EVENT_OPTIONS.map(evt => (
                    <button
                      key={evt.value}
                      onClick={() => { setSelectedEvent(evt.value); setStep(3); }}
                      style={{
                        padding: '16px 12px', borderRadius: '12px', cursor: 'pointer', textAlign: 'center',
                        background: selectedEvent === evt.value ? `${evt.color}15` : 'rgba(255,255,255,0.03)',
                        border: `1px solid ${selectedEvent === evt.value ? `${evt.color}50` : 'var(--border)'}`,
                        transition: 'all 0.15s ease',
                      }}
                    >
                      <div style={{ fontSize: '24px', marginBottom: '6px' }}>{evt.emoji}</div>
                      <div style={{ fontSize: '13px', fontWeight: 700, color: selectedEvent === evt.value ? evt.color : '#fff' }}>
                        {evt.label}
                      </div>
                    </button>
                  ))}
                </div>
              </motion.div>
            )}

            {/* Step 3: Send — Delivery Options */}
            {step >= 3 && selectedEvent && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                style={{
                  background: 'var(--card-bg)', border: '1px solid rgba(203,255,0,0.3)', borderRadius: '16px',
                  padding: '32px',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '24px' }}>
                  <div style={{
                    width: '32px', height: '32px', borderRadius: '50%',
                    background: 'rgba(203,255,0,0.15)', color: '#cbff00',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    fontWeight: 800, fontSize: '14px',
                  }}>3</div>
                  <h3 style={{ fontSize: '18px', fontWeight: 700, color: '#fff', margin: 0 }}>Send Message</h3>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  {/* WhatsApp - Primary */}
                  <button
                    onClick={phone.trim().length >= 10 ? handleWhatsAppSend : handleWhatsAppSendSelf}
                    style={{
                      width: '100%', padding: '18px 20px', borderRadius: '14px', fontSize: '16px', fontWeight: 700,
                      background: 'linear-gradient(135deg, #25D366, #128C7E)',
                      color: '#fff', border: 'none', cursor: 'pointer',
                      display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '12px',
                      boxShadow: '0 4px 20px rgba(37,211,102,0.25)',
                    }}
                  >
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="white">
                      <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/>
                    </svg>
                    {phone.trim().length >= 10
                      ? `Send via WhatsApp to ${phone}`
                      : 'Open on WhatsApp (share with anyone)'}
                  </button>
                  <p style={{ fontSize: '12px', color: 'var(--text-muted)', textAlign: 'center', margin: '-4px 0 4px' }}>
                    Zero setup • Opens WhatsApp with message pre-filled • Just tap Send
                  </p>

                  {/* Telegram - Automated */}
                  <div style={{
                    borderTop: '1px solid var(--border)', paddingTop: '16px', marginTop: '4px',
                  }}>
                    <button
                      onClick={() => setShowTelegramSetup(!showTelegramSetup)}
                      style={{
                        width: '100%', padding: '16px 20px', borderRadius: '12px', fontSize: '15px', fontWeight: 700,
                        background: 'rgba(0,136,204,0.1)', color: '#0088CC',
                        border: '1px solid rgba(0,136,204,0.3)', cursor: 'pointer',
                        display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px',
                      }}
                    >
                      <svg width="20" height="20" viewBox="0 0 24 24" fill="#0088CC">
                        <path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/>
                      </svg>
                      Send via Telegram (Automated — No Manual Click)
                      <ChevronDown size={16} style={{ transform: showTelegramSetup ? 'rotate(180deg)' : 'rotate(0)', transition: '0.2s' }} />
                    </button>

                    <AnimatePresence>
                      {showTelegramSetup && (
                        <motion.div
                          initial={{ height: 0, opacity: 0 }}
                          animate={{ height: 'auto', opacity: 1 }}
                          exit={{ height: 0, opacity: 0 }}
                          style={{ overflow: 'hidden' }}
                        >
                          <div style={{
                            marginTop: '16px', padding: '20px', borderRadius: '12px',
                            background: 'rgba(0,136,204,0.04)', border: '1px solid rgba(0,136,204,0.15)',
                          }}>
                            <p style={{ fontSize: '14px', color: 'var(--text-secondary)', marginBottom: '16px', lineHeight: 1.6 }}>
                              <strong style={{ color: '#0088CC' }}>One-time setup (1 min):</strong><br />
                              1. Open Telegram → Search <strong>@BotFather</strong> → Send <code style={{ background: 'rgba(0,136,204,0.1)', padding: '2px 6px', borderRadius: '4px', color: '#0088CC' }}>/newbot</code><br />
                              2. Give it a name (e.g. "LifeSync SBI") → Copy the <strong>Bot Token</strong><br />
                              3. Open your new bot in Telegram → Send <code style={{ background: 'rgba(0,136,204,0.1)', padding: '2px 6px', borderRadius: '4px', color: '#0088CC' }}>/start</code><br />
                              4. Visit <a href="https://api.telegram.org/bot{YOUR_TOKEN}/getUpdates" target="_blank" rel="noopener"
                                style={{ color: '#0088CC' }}>api.telegram.org/bot&#123;TOKEN&#125;/getUpdates</a> to get your <strong>Chat ID</strong>
                            </p>

                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '14px' }}>
                              <div>
                                <label style={{ fontSize: '12px', color: 'var(--text-muted)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>
                                  Bot Token
                                </label>
                                <input
                                  type="text"
                                  value={telegramBotToken}
                                  onChange={e => setTelegramBotToken(e.target.value)}
                                  placeholder="123456:ABC-DEF..."
                                  style={{
                                    width: '100%', padding: '10px 12px', borderRadius: '8px', fontSize: '14px',
                                    background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border)', color: '#fff',
                                    outline: 'none', boxSizing: 'border-box',
                                  }}
                                />
                              </div>
                              <div>
                                <label style={{ fontSize: '12px', color: 'var(--text-muted)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>
                                  Your Chat ID
                                </label>
                                <input
                                  type="text"
                                  value={telegramChatId}
                                  onChange={e => setTelegramChatId(e.target.value)}
                                  placeholder="e.g. 123456789"
                                  style={{
                                    width: '100%', padding: '10px 12px', borderRadius: '8px', fontSize: '14px',
                                    background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border)', color: '#fff',
                                    outline: 'none', boxSizing: 'border-box',
                                  }}
                                />
                              </div>
                            </div>

                            <button
                              onClick={handleTelegramSend}
                              disabled={!telegramBotToken || !telegramChatId || sending}
                              style={{
                                width: '100%', padding: '12px', borderRadius: '10px', fontSize: '14px', fontWeight: 700,
                                background: telegramBotToken && telegramChatId ? '#0088CC' : 'rgba(255,255,255,0.05)',
                                color: telegramBotToken && telegramChatId ? '#fff' : 'var(--text-muted)',
                                border: 'none', cursor: telegramBotToken && telegramChatId ? 'pointer' : 'not-allowed',
                                display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px',
                              }}
                            >
                              {sending ? <><Loader2 size={16} className="spin" /> Sending...</> : <><Send size={16} /> Send to Telegram</>}
                            </button>
                          </div>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>

                  {/* Email */}
                  <button
                    onClick={handleEmailSend}
                    style={{
                      width: '100%', padding: '14px 20px', borderRadius: '12px', fontSize: '15px', fontWeight: 700,
                      background: 'rgba(255,255,255,0.04)', color: 'var(--text-secondary)',
                      border: '1px solid var(--border)', cursor: 'pointer',
                      display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px',
                    }}
                  >
                    <Mail size={18} />
                    Send via Email
                  </button>
                </div>
              </motion.div>
            )}
          </div>

          {/* Right — Message Preview */}
          <div>
            <div style={{
              background: 'var(--card-bg)', border: '1px solid var(--border)', borderRadius: '16px',
              padding: '32px', position: 'sticky', top: '80px',
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
                <h3 style={{ fontSize: '18px', fontWeight: 700, color: '#fff', margin: 0, display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <MessageSquare size={18} style={{ color: '#25D366' }} />
                  Message Preview
                </h3>
                {generatedMessage && (
                  <button
                    onClick={handleCopy}
                    style={{
                      padding: '6px 14px', borderRadius: '8px', fontSize: '12px', fontWeight: 600,
                      background: copied ? 'rgba(52,211,153,0.12)' : 'rgba(255,255,255,0.05)',
                      color: copied ? '#34d399' : 'var(--text-secondary)',
                      border: '1px solid var(--border)', cursor: 'pointer',
                      display: 'flex', alignItems: 'center', gap: '6px',
                    }}
                  >
                    <Copy size={12} /> {copied ? 'Copied!' : 'Copy'}
                  </button>
                )}
              </div>

              {/* WhatsApp-style chat bubble */}
              <div style={{
                background: '#0b141a',
                borderRadius: '12px',
                padding: '24px',
                minHeight: '300px',
                backgroundImage: 'url("data:image/svg+xml,%3Csvg width=\'400\' height=\'400\' xmlns=\'http://www.w3.org/2000/svg\'%3E%3Cdefs%3E%3Cpattern id=\'p\' width=\'20\' height=\'20\' patternUnits=\'userSpaceOnUse\'%3E%3Ccircle cx=\'10\' cy=\'10\' r=\'0.5\' fill=\'rgba(255,255,255,0.03)\'/%3E%3C/pattern%3E%3C/defs%3E%3Crect width=\'400\' height=\'400\' fill=\'url(%23p)\'/%3E%3C/svg%3E")',
              }}>
                {/* Chat header */}
                <div style={{
                  display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '20px',
                  paddingBottom: '16px', borderBottom: '1px solid rgba(255,255,255,0.06)',
                }}>
                  <div style={{
                    width: '40px', height: '40px', borderRadius: '50%',
                    background: 'linear-gradient(135deg, #005BAA, #0078D4)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    fontSize: '14px', fontWeight: 800, color: '#fff',
                  }}>SBI</div>
                  <div>
                    <div style={{ fontSize: '15px', fontWeight: 700, color: '#fff' }}>SBI LifeSync</div>
                    <div style={{ fontSize: '11px', color: '#25D366' }}>● online</div>
                  </div>
                </div>

                {generatedMessage ? (
                  <motion.div
                    key={selectedEvent + name}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    style={{
                      background: '#1f2c33',
                      borderRadius: '0 12px 12px 12px',
                      padding: '14px 16px',
                      maxWidth: '95%',
                    }}
                  >
                    <div style={{
                      fontSize: '14px', color: '#e4e6eb', lineHeight: 1.7,
                      whiteSpace: 'pre-wrap', wordBreak: 'break-word',
                    }}>
                      {generatedMessage.split('\n').map((line, i) => {
                        const formatted = line.replace(/\*(.*?)\*/g, '<b style="color:#fff">$1</b>');
                        const formatted2 = formatted.replace(/_(.*?)_/g, '<i style="color:#8696a0">$1</i>');
                        return <div key={i} dangerouslySetInnerHTML={{ __html: formatted2 || '&nbsp;' }} />;
                      })}
                    </div>
                    <div style={{ textAlign: 'right', marginTop: '6px', display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: '6px' }}>
                      <Clock size={11} style={{ color: '#8696a0' }} />
                      <span style={{ fontSize: '11px', color: '#8696a0' }}>
                        {new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
                      </span>
                    </div>
                  </motion.div>
                ) : (
                  <div style={{
                    textAlign: 'center', padding: '60px 20px',
                    color: 'var(--text-muted)', fontSize: '14px',
                  }}>
                    <MessageSquare size={40} style={{ opacity: 0.2, marginBottom: '12px' }} />
                    <p>Enter your name and select a life event to preview</p>
                  </div>
                )}
              </div>

              {/* Product info */}
              {selectedEventObj && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  style={{
                    marginTop: '20px', padding: '16px 20px', borderRadius: '10px',
                    background: `${selectedEventObj.color}08`,
                    border: `1px solid ${selectedEventObj.color}20`,
                  }}
                >
                  <div style={{ fontSize: '12px', color: 'var(--text-muted)', fontWeight: 600, marginBottom: '4px' }}>
                    RECOMMENDED PRODUCT
                  </div>
                  <div style={{ fontSize: '16px', fontWeight: 700, color: selectedEventObj.color }}>
                    {selectedEventObj.product}
                  </div>
                  <div style={{ fontSize: '13px', color: 'var(--text-secondary)', marginTop: '4px' }}>
                    Triggered by: {selectedEventObj.emoji} {selectedEventObj.label} detection
                  </div>
                </motion.div>
              )}
            </div>
          </div>
        </div>
      )}

      <style>{`
        @keyframes spin { to { transform: rotate(360deg); } }
        .spin { animation: spin 1s linear infinite; }
      `}</style>
    </div>
  );
}
