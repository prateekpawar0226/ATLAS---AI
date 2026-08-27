import React, { useState } from 'react';
import {
  MessageSquare,
  Bot,
  Send,
  CheckCircle2,
  XCircle,
  Shield,
} from 'lucide-react';

interface ChatMessage {
  id: string;
  sender: string;
  avatarColor: string;
  timestamp: string;
  content: string;
  isBot?: boolean;
  hasApprovalCard?: boolean;
  approvalStatus?: 'pending' | 'approved' | 'rejected';
}

interface EnterpriseChatBridgeModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const EnterpriseChatBridgeModal: React.FC<EnterpriseChatBridgeModalProps> = ({
  isOpen,
  onClose,
}) => {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'msg-1',
      sender: 'Alex Rivera (VP Eng)',
      avatarColor: '#1a73e8',
      timestamp: '10:14 AM',
      content: '@Sophia can you summarize our Q3 enterprise market strategy and verify currency hedging?',
    },
    {
      id: 'msg-2',
      sender: 'Sophia Vance (Strategy AI)',
      avatarColor: '#673ab7',
      timestamp: '10:14 AM',
      isBot: true,
      content:
        'Based on our FY26 strategy handbook and live European Central Bank FX rates (Frankfurter API), I have synthesized our Q3 plan. Total projected efficiency savings stand at **$34,500/month** with EUR/USD hedged at 1.084.\n\nI have delegated the SOC 2 compliance verification to @Marcus and the pricing model to @Morgan.',
    },
    {
      id: 'msg-3',
      sender: 'Marcus Sterling (Security AI)',
      avatarColor: '#ea4335',
      timestamp: '10:15 AM',
      isBot: true,
      content:
        'Audit complete: 100% MFA compliance confirmed across AWS IAM and zero secret leakage detected in audit logs.',
      hasApprovalCard: true,
      approvalStatus: 'pending',
    },
  ]);

  const [inputVal, setInputVal] = useState('');
  const [isTyping, setIsTyping] = useState(false);

  if (!isOpen) return null;

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputVal.trim()) return;

    const userMsg: ChatMessage = {
      id: `msg-${Date.now()}`,
      sender: 'You (Workspace Member)',
      avatarColor: '#137333',
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      content: inputVal,
    };

    setMessages((prev) => [...prev, userMsg]);
    const currentInput = inputVal;
    setInputVal('');
    setIsTyping(true);

    setTimeout(() => {
      setIsTyping(false);
      const lower = currentInput.toLowerCase();
      let botResponse = 'Received your inquiry. Grounded reasoning complete.';

      if (lower.includes('leave') || lower.includes('pto')) {
        botResponse = 'Aria Chen: According to Section 4.2 of the Acme Employee Handbook, full-time employees accrue 24 days of paid annual leave with 5 days automatic rollover.';
      } else if (lower.includes('security') || lower.includes('soc')) {
        botResponse = 'Marcus Sterling: SOC 2 Type II controls verified. Logical access controls and AES-256 backup encryption are fully compliant.';
      } else if (lower.includes('cloud') || lower.includes('cost')) {
        botResponse = 'Ethan Walker: Cloud FinOps analysis shows cluster utilization at 88.4% with cross-region DNS health failover active across us-east-1 and us-west-2.';
      } else {
        botResponse = 'Sophia Vance: Grounded in organization knowledge base and live public data feeds. All guardrails passed with zero secret leakage.';
      }

      setMessages((prev) => [
        ...prev,
        {
          id: `msg-${Date.now() + 1}`,
          sender: 'ATLAS AI Assistant',
          avatarColor: '#1a73e8',
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
          isBot: true,
          content: botResponse,
        },
      ]);
    }, 700);
  };

  const handleApprove = (msgId: string, approved: boolean) => {
    setMessages((prev) =>
      prev.map((m) =>
        m.id === msgId
          ? { ...m, approvalStatus: approved ? 'approved' : 'rejected' }
          : m
      )
    );
  };

  return (
    <div className="modal-backdrop" style={{ zIndex: 1200 }}>
      <div
        className="modal-container google-card"
        style={{
          maxWidth: '820px',
          width: '95%',
          height: '80vh',
          display: 'flex',
          flexDirection: 'column',
          padding: 0,
          borderRadius: '16px',
          overflow: 'hidden',
        }}
      >
        {/* Header */}
        <div
          style={{
            padding: '1rem 1.5rem',
            borderBottom: '1px solid #e0e3e7',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            background: '#ffffff',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div
              style={{
                width: '36px',
                height: '36px',
                borderRadius: '8px',
                background: '#4a154b',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#ffffff',
              }}
            >
              <MessageSquare size={18} />
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                <h3 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 800, color: '#202124' }}>
                  #general-enterprise-ai
                </h3>
                <span className="google-pill google-pill-green" style={{ fontSize: '0.68rem', padding: '0.1rem 0.45rem' }}>
                  Connected to Slack & MS Teams
                </span>
              </div>
              <span style={{ fontSize: '0.75rem', color: '#5f6368' }}>
                Mention @Sophia, @Marcus, @Ethan, or @Aria to collaborate directly
              </span>
            </div>
          </div>

          <button
            onClick={onClose}
            style={{
              background: '#f1f3f4',
              border: 'none',
              borderRadius: '50%',
              width: '32px',
              height: '32px',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            ✕
          </button>
        </div>

        {/* Message Feed */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1rem', background: '#f8fafd' }}>
          {messages.map((msg) => (
            <div
              key={msg.id}
              style={{
                display: 'flex',
                gap: '0.85rem',
                background: '#ffffff',
                padding: '0.9rem 1.1rem',
                borderRadius: '12px',
                border: '1px solid #dadce0',
                boxShadow: '0 1px 2px rgba(60,64,67,0.06)',
              }}
            >
              <div
                style={{
                  width: '34px',
                  height: '34px',
                  borderRadius: '8px',
                  background: msg.avatarColor,
                  color: '#ffffff',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontWeight: 700,
                  fontSize: '0.8rem',
                  flexShrink: 0,
                }}
              >
                {msg.isBot ? <Bot size={18} /> : msg.sender[0]}
              </div>

              <div style={{ flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
                  <span style={{ fontWeight: 700, fontSize: '0.85rem', color: '#202124' }}>
                    {msg.sender}
                  </span>
                  <span style={{ fontSize: '0.72rem', color: '#80868b' }}>
                    {msg.timestamp}
                  </span>
                </div>

                <p style={{ fontSize: '0.84rem', color: '#3c4043', margin: 0, lineHeight: 1.45, whiteSpace: 'pre-line' }}>
                  {msg.content}
                </p>

                {/* 1-Click Interactive Block Kit Approval Card */}
                {msg.hasApprovalCard && (
                  <div
                    style={{
                      marginTop: '0.75rem',
                      padding: '0.85rem',
                      background: '#f8fafd',
                      border: '1px solid #e0e3e7',
                      borderRadius: '8px',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.5rem' }}>
                      <Shield size={14} color="#1a73e8" />
                      <span style={{ fontSize: '0.78rem', fontWeight: 700, color: '#202124' }}>
                        Executive Sign-Off: Export SOC 2 Evidence Manifest
                      </span>
                    </div>

                    {msg.approvalStatus === 'pending' ? (
                      <div style={{ display: 'flex', gap: '0.5rem' }}>
                        <button
                          onClick={() => handleApprove(msg.id, true)}
                          style={{
                            padding: '0.4rem 0.85rem',
                            background: '#137333',
                            color: '#ffffff',
                            border: 'none',
                            borderRadius: '6px',
                            fontSize: '0.76rem',
                            fontWeight: 700,
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.3rem',
                          }}
                        >
                          <CheckCircle2 size={13} />
                          <span>1-Click Approve</span>
                        </button>
                        <button
                          onClick={() => handleApprove(msg.id, false)}
                          style={{
                            padding: '0.4rem 0.85rem',
                            background: '#ffffff',
                            color: '#ea4335',
                            border: '1px solid #fad2cf',
                            borderRadius: '6px',
                            fontSize: '0.76rem',
                            fontWeight: 600,
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '0.3rem',
                          }}
                        >
                          <XCircle size={13} />
                          <span>Reject</span>
                        </button>
                      </div>
                    ) : msg.approvalStatus === 'approved' ? (
                      <span className="google-pill google-pill-green" style={{ fontSize: '0.74rem' }}>
                        <CheckCircle2 size={13} />
                        <span>Approved & Signed by Executive Signer</span>
                      </span>
                    ) : (
                      <span className="google-pill google-pill-red" style={{ fontSize: '0.74rem' }}>
                        <XCircle size={13} />
                        <span>Action Rejected</span>
                      </span>
                    )}
                  </div>
                )}
              </div>
            </div>
          ))}

          {isTyping && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#5f6368', fontSize: '0.78rem' }}>
              <Bot size={16} color="#1a73e8" />
              <span>ATLAS AI Employee is typing grounded response...</span>
            </div>
          )}
        </div>

        {/* Input Bar */}
        <form onSubmit={handleSend} style={{ padding: '1rem 1.5rem', background: '#ffffff', borderTop: '1px solid #e0e3e7', display: 'flex', gap: '0.65rem' }}>
          <input
            type="text"
            value={inputVal}
            onChange={(e) => setInputVal(e.target.value)}
            placeholder="Type a message (e.g. @Sophia, @Marcus, what is our leave policy?)..."
            style={{
              flex: 1,
              padding: '0.65rem 0.95rem',
              borderRadius: '8px',
              border: '1px solid #dadce0',
              outline: 'none',
              fontSize: '0.85rem',
              background: '#f8fafd',
            }}
          />
          <button
            type="submit"
            className="google-btn-primary"
            style={{
              padding: '0.65rem 1.25rem',
              fontSize: '0.85rem',
              display: 'flex',
              alignItems: 'center',
              gap: '0.4rem',
            }}
          >
            <Send size={14} />
            <span>Send</span>
          </button>
        </form>
      </div>
    </div>
  );
};
