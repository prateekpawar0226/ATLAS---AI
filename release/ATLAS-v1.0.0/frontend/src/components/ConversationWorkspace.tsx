import React, { useState, useEffect, useRef } from 'react';
import {
  Send,
  Bot,
  User,
  Sparkles,
  AlertCircle,
  PlusCircle,
  ChevronDown,
  ChevronUp,
  Shield,
  Clock,
  BookOpen,
  FileText,
  Bookmark,
  Calculator,
  Search,
  CheckCircle2,
  Wrench,
  Brain,
  Volume2,
} from 'lucide-react';
import { Employee, Conversation, Message } from '../types';
import { apiService } from '../services/api';
import { KnowledgeManager } from './KnowledgeManager';
import { MemoryManager } from './MemoryManager';
import { TreeOfThoughtVisualizer } from './TreeOfThoughtVisualizer';
import { audioSynthesizer } from '../utils/audioSynthesis';

interface ConversationWorkspaceProps {
  employee: Employee | null;
}

export const ConversationWorkspace: React.FC<ConversationWorkspaceProps> = ({ employee }) => {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversation, setActiveConversation] = useState<Conversation | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputContent, setInputContent] = useState('');
  const [isLoadingConversations, setIsLoadingConversations] = useState(false);
  const [isLoadingMessages, setIsLoadingMessages] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showInstructions, setShowInstructions] = useState(false);

  // Knowledge Base & Memory State
  const [isKnowledgeOpen, setIsKnowledgeOpen] = useState(false);
  const [docCount, setDocCount] = useState<number>(0);
  const [isMemoryOpen, setIsMemoryOpen] = useState(false);
  const [memoryCount, setMemoryCount] = useState<number>(0);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Auto-scroll to bottom of messages
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isSending]);

  // Load document and memory counts for badges
  const loadDocCount = async () => {
    if (!employee) return;
    try {
      const docs = await apiService.listDocuments(employee.id);
      setDocCount(docs.filter((d) => d.status === 'ready').length);
    } catch {
      // Ignore
    }
  };

  const loadMemoryCount = async () => {
    if (!employee) return;
    try {
      const mems = await apiService.listMemories(employee.id, 'ACTIVE');
      setMemoryCount(mems.total_memories);
    } catch {
      // Ignore
    }
  };

  // Load conversations when selected employee changes
  useEffect(() => {
    if (!employee) {
      setConversations([]);
      setActiveConversation(null);
      setMessages([]);
      setDocCount(0);
      setMemoryCount(0);
      return;
    }

    loadDocCount();
    loadMemoryCount();

    const loadConversations = async () => {
      setIsLoadingConversations(true);
      setError(null);
      try {
        const convList = await apiService.listConversations(employee.id);
        setConversations(convList);

        if (convList.length > 0) {
          setActiveConversation(convList[0]);
        } else if (employee.status === 'active') {
          // Automatically initiate the first conversation
          const newConv = await apiService.createConversation(employee.id);
          setConversations([newConv]);
          setActiveConversation(newConv);
        } else {
          setActiveConversation(null);
        }
      } catch (err: any) {
        setError(err.message || 'Failed to load conversations.');
      } finally {
        setIsLoadingConversations(false);
      }
    };

    loadConversations();
  }, [employee]);

  // Load messages when active conversation changes
  useEffect(() => {
    if (!activeConversation) {
      setMessages([]);
      return;
    }

    const loadMessages = async () => {
      setIsLoadingMessages(true);
      setError(null);
      try {
        const msgs = await apiService.getConversationMessages(activeConversation.id);
        setMessages(msgs);
      } catch (err: any) {
        setError(err.message || 'Failed to load messages.');
      } finally {
        setIsLoadingMessages(false);
      }
    };

    loadMessages();
  }, [activeConversation]);

  const handleStartNewConversation = async () => {
    if (!employee || employee.status !== 'active') return;
    setIsLoadingConversations(true);
    setError(null);
    try {
      const newConv = await apiService.createConversation(employee.id);
      setConversations((prev) => [newConv, ...prev]);
      setActiveConversation(newConv);
      setMessages([]);
    } catch (err: any) {
      setError(err.message || 'Failed to create new conversation.');
    } finally {
      setIsLoadingConversations(false);
    }
  };

  const handleSendMessage = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!inputContent.trim() || !activeConversation || isSending) return;

    const contentToSend = inputContent.trim();
    setInputContent('');
    setIsSending(true);
    setError(null);

    // Optimistically render user message
    const tempUserMsg: Message = {
      id: `temp-${Date.now()}`,
      conversation_id: activeConversation.id,
      role: 'user',
      content: contentToSend,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);

    try {
      const response = await apiService.sendMessage(activeConversation.id, contentToSend);
      // Attach returned sources and tool executions to the assistant message
      const assistantWithMetadata: Message = {
        ...response.assistant_message,
        sources: response.sources,
        tool_executions: response.tool_executions,
      };

      // Replace optimistic message with actual persisted messages
      setMessages((prev) => [
        ...prev.filter((m) => m.id !== tempUserMsg.id),
        response.user_message,
        assistantWithMetadata,
      ]);
    } catch (err: any) {
      setError(err.message || 'AI generation failed.');
      // Refresh messages from server to ensure sync
      if (activeConversation) {
        const serverMsgs = await apiService.getConversationMessages(activeConversation.id).catch(() => []);
        if (serverMsgs.length > 0) {
          setMessages(serverMsgs);
        }
      }
    } finally {
      setIsSending(false);
      if (textareaRef.current) {
        textareaRef.current.focus();
      }
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const renderToolIcon = (toolName: string) => {
    switch (toolName) {
      case 'calculator':
        return <Calculator size={13} className="text-cyan" />;
      case 'get_current_datetime':
        return <Clock size={13} className="text-cyan" />;
      case 'search_knowledge':
        return <Search size={13} className="text-cyan" />;
      default:
        return <Wrench size={13} className="text-cyan" />;
    }
  };

  const renderToolSummary = (toolName: string, inputMeta: any, outputMeta: any) => {
    switch (toolName) {
      case 'calculator':
        return `Calculated: ${inputMeta.expression || ''} = ${outputMeta.result ?? outputMeta.error ?? ''}`;
      case 'get_current_datetime':
        return `Server Date/Time: ${outputMeta.datetime || outputMeta.time || 'UTC'}`;
      case 'search_knowledge':
        return `Searched Knowledge: "${inputMeta.query || ''}" (${outputMeta.results_count ?? 0} matches)`;
      default:
        return `Used tool: ${toolName}`;
    }
  };

  if (!employee) {
    return (
      <div className="workspace-empty-state">
        <div className="empty-content">
          <Bot size={48} className="text-cyan mb-4 animate-float" />
          <h3>Select an AI Employee</h3>
          <p>Choose an AI Employee from the directory on the left or deploy a new employee to begin collaboration.</p>
        </div>
      </div>
    );
  }

  const isArchived = employee.status === 'archived';

  return (
    <div className="workspace-container">
      {/* Workspace Header */}
      <div className="workspace-header">
        <div className="employee-info-col">
          <div className="employee-title-row">
            <div className="emp-badge-avatar">
              <Bot size={22} className="text-cyan" />
            </div>
            <div>
              <div className="title-with-badge">
                <h2>{employee.name}</h2>
                <span className={`status-pill-sm status-${employee.status}`}>
                  {employee.status}
                </span>
              </div>
              <p className="employee-role-subtitle">{employee.role}</p>
            </div>
          </div>
        </div>

        <div className="workspace-actions">
          {/* Knowledge Base Trigger */}
          <button
            className="btn-secondary btn-sm btn-knowledge-trigger"
            onClick={() => setIsKnowledgeOpen(true)}
            title="Manage and search uploaded knowledge documents"
          >
            <BookOpen size={15} className="text-cyan" />
            <span>Knowledge Base</span>
            {docCount > 0 && <span className="doc-count-badge">{docCount}</span>}
          </button>

          {/* Learned Memories Trigger */}
          <button
            className="btn-secondary btn-sm btn-memory-trigger"
            onClick={() => setIsMemoryOpen(true)}
            title="Inspect and manage learned employee memories"
          >
            <Brain size={15} className="text-cyan" />
            <span>Memories</span>
            {memoryCount > 0 && <span className="doc-count-badge memory-badge">{memoryCount}</span>}
          </button>

          {conversations.length > 1 && (
            <select
              className="conversation-select"
              value={activeConversation?.id || ''}
              onChange={(e) => {
                const found = conversations.find((c) => c.id === e.target.value);
                if (found) setActiveConversation(found);
              }}
            >
              {conversations.map((c, i) => (
                <option key={c.id} value={c.id}>
                  Session {conversations.length - i} ({new Date(c.created_at).toLocaleTimeString()})
                </option>
              ))}
            </select>
          )}

          {!isArchived && (
            <button
              className="btn-secondary btn-sm"
              onClick={handleStartNewConversation}
              disabled={isLoadingConversations}
              title="Start a fresh conversation thread"
            >
              <PlusCircle size={15} />
              <span>New Session</span>
            </button>
          )}
        </div>
      </div>

      {/* Collapsible System Instructions Frame */}
      <div className="instructions-banner">
        <button
          className="instructions-toggle"
          onClick={() => setShowInstructions(!showInstructions)}
        >
          <div className="toggle-label">
            <Shield size={14} className="text-cyan" />
            <span>AI Employee Mandate & Grounding Context</span>
          </div>
          {showInstructions ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
        </button>

        {showInstructions && (
          <div className="instructions-content">
            <div className="instruction-block">
              <strong>Core Responsibilities:</strong>
              <p>{employee.responsibilities}</p>
            </div>
            <div className="instruction-block">
              <strong>System Instructions:</strong>
              <p>{employee.system_instructions}</p>
            </div>
          </div>
        )}
      </div>

      {/* Error Notification */}
      {error && (
        <div className="workspace-alert alert-error">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {/* Messages Thread Feed */}
      <div className="messages-feed">
        {isLoadingMessages ? (
          <div className="messages-loading">
            <Clock className="spin-animation text-cyan" size={24} />
            <p>Retrieving conversation history...</p>
          </div>
        ) : messages.length === 0 ? (
          <div className="conversation-placeholder">
            <Sparkles size={32} className="text-cyan mb-2" />
            <h4>Conversation initialized with {employee.name}</h4>
            <p>
              {employee.name} is ready with integrated tools (Calculator, DateTime, Knowledge Search). Upload company documents or ask questions to test execution.
            </p>
          </div>
        ) : (
          messages.map((msg) => {
            const isUser = msg.role === 'user';
            return (
              <div
                key={msg.id}
                className={`message-row ${isUser ? 'user-row' : 'assistant-row'}`}
              >
                <div className={`message-avatar ${isUser ? 'avatar-user' : 'avatar-assistant'}`}>
                  {isUser ? <User size={16} /> : <Bot size={16} />}
                </div>
                <div className="message-bubble-wrapper">
                  <div className="message-meta-header">
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
                      <span className="sender-name">{isUser ? 'You' : employee.name}</span>
                      {!isUser && (
                        <button
                          onClick={() => audioSynthesizer.speak(msg.content, employee.name)}
                          style={{
                            background: 'none',
                            border: 'none',
                            cursor: 'pointer',
                            padding: '0 0.2rem',
                            color: '#1a73e8',
                            display: 'flex',
                            alignItems: 'center',
                          }}
                          title="Read out response aloud (Voice Synthesis)"
                        >
                          <Volume2 size={13} />
                        </button>
                      )}
                    </div>
                    <span className="message-time">
                      {new Date(msg.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </span>
                  </div>

                  {/* Tool Execution Badges (rendered above assistant reply) */}
                  {!isUser && msg.tool_executions && msg.tool_executions.length > 0 && (
                    <div className="tool-executions-card">
                      <div className="tool-executions-header">
                        <CheckCircle2 size={12} className="text-cyan" />
                        <span>Tools Executed ({msg.tool_executions.length})</span>
                      </div>
                      <div className="tool-executions-list">
                        {msg.tool_executions.map((te, idx) => (
                          <div key={idx} className={`tool-execution-pill status-${te.status}`}>
                            {renderToolIcon(te.tool_name)}
                            <span className="tool-pill-text">
                              {renderToolSummary(te.tool_name, te.input_metadata, te.output_metadata)}
                            </span>
                            <span className="tool-duration">{te.duration_ms}ms</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  <div className="message-content">
                    <p>{msg.content}</p>
                  </div>

                  {/* Grounded Reference Sources Section */}
                  {!isUser && msg.sources && msg.sources.length > 0 && (
                    <div className="sources-card">
                      <div className="sources-header">
                        <Bookmark size={12} className="text-cyan" />
                        <span>Grounded Sources ({msg.sources.length})</span>
                      </div>
                      <div className="sources-pills-row">
                        {msg.sources.map((src, i) => (
                          <div key={i} className="source-pill" title={`Match: ${(src.similarity * 100).toFixed(1)}%`}>
                            <FileText size={12} className="text-cyan" />
                            <span className="source-name">{src.filename}</span>
                            {src.page_number && <span className="source-page">p.{src.page_number}</span>}
                            <span className="source-sim">{(src.similarity * 100).toFixed(0)}%</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Tree of Thought Reasoning Visualizer */}
                  {!isUser && (
                    <TreeOfThoughtVisualizer
                      employeeName={employee.name}
                      taskGoal={msg.content.slice(0, 80)}
                    />
                  )}
                </div>
              </div>
            );
          })
        )}

        {isSending && (
          <div className="message-row assistant-row">
            <div className="message-avatar avatar-assistant">
              <Bot size={16} />
            </div>
            <div className="message-bubble-wrapper">
              <div className="message-meta-header">
                <span className="sender-name">{employee.name}</span>
                <span className="typing-badge">Reasoning & Executing Tools...</span>
              </div>
              <div className="typing-indicator">
                <span className="typing-dot" />
                <span className="typing-dot" />
                <span className="typing-dot" />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Message Input Box */}
      <div className="workspace-input-area">
        {isArchived ? (
          <div className="archived-input-banner">
            <AlertCircle size={16} />
            <span>This AI Employee is archived. Interactions and new sessions are disabled.</span>
          </div>
        ) : (
          <form onSubmit={handleSendMessage} className="message-input-form">
            <textarea
              ref={textareaRef}
              id="message-input-box"
              className="message-textarea"
              rows={2}
              placeholder={`Message ${employee.name}... (e.g. 'Calculate 125000 * 0.18' or ask about policies)`}
              value={inputContent}
              onChange={(e) => setInputContent(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={isSending || !activeConversation}
            />
            <button
              id="send-message-btn"
              type="submit"
              className="btn-send"
              disabled={!inputContent.trim() || isSending || !activeConversation}
              title="Send Message"
            >
              <Send size={18} />
            </button>
          </form>
        )}
      </div>

      {/* Knowledge Manager Modal */}
      <KnowledgeManager
        employee={employee}
        isOpen={isKnowledgeOpen}
        onClose={() => setIsKnowledgeOpen(false)}
        onDocumentChange={loadDocCount}
      />

      {/* Memory Manager Modal */}
      {isMemoryOpen && (
        <MemoryManager
          employee={employee}
          onClose={() => {
            setIsMemoryOpen(false);
            loadMemoryCount();
          }}
        />
      )}
    </div>
  );
};
