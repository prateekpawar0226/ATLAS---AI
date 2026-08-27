import React, { useState, useEffect } from 'react';
import {
  Brain,
  Plus,
  Trash2,
  Archive,
  Edit2,
  Clock,
  Sparkles,
  Search,
  RefreshCw,
  X,
  Check,
  AlertCircle,
} from 'lucide-react';
import { MemoryItem, MemoryType, Employee } from '../types';
import { apiService } from '../services/api';

interface MemoryManagerProps {
  employee: Employee;
  onClose: () => void;
}

export const MemoryManager: React.FC<MemoryManagerProps> = ({ employee, onClose }) => {
  const [memories, setMemories] = useState<MemoryItem[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [filterType, setFilterType] = useState<string>('ALL');
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  // Add / Edit Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingMemory, setEditingMemory] = useState<MemoryItem | null>(null);
  const [formContent, setFormContent] = useState('');
  const [formType, setFormType] = useState<MemoryType>('EXPLICIT_MEMORY');
  const [formImportance, setFormImportance] = useState<number>(0.7);
  const [isSaving, setIsSaving] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  const loadMemories = async () => {
    setIsLoading(true);
    try {
      const data = await apiService.listMemories(employee.id, 'ACTIVE');
      setMemories(data.memories);
    } catch (err: any) {
      console.error('Failed to load memories:', err);
      setStatusMessage(`Error loading memories: ${err.message || 'Unknown error'}`);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadMemories();
  }, [employee.id]);

  const handleOpenAddModal = () => {
    setEditingMemory(null);
    setFormContent('');
    setFormType('EXPLICIT_MEMORY');
    setFormImportance(0.7);
    setFormError(null);
    setIsModalOpen(true);
  };

  const handleOpenEditModal = (mem: MemoryItem) => {
    setEditingMemory(mem);
    setFormContent(mem.content);
    setFormType(mem.memory_type);
    setFormImportance(mem.importance);
    setFormError(null);
    setIsModalOpen(true);
  };

  const handleSaveMemory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formContent.trim()) {
      setFormError('Memory content cannot be empty.');
      return;
    }

    setIsSaving(true);
    setFormError(null);
    try {
      if (editingMemory) {
        await apiService.updateMemory(employee.id, editingMemory.id, {
          content: formContent.trim(),
          memory_type: formType,
          importance: formImportance,
        });
        setStatusMessage('Memory successfully updated.');
      } else {
        await apiService.createMemory(employee.id, {
          content: formContent.trim(),
          memory_type: formType,
          importance: formImportance,
        });
        setStatusMessage('Explicit memory successfully created.');
      }
      setIsModalOpen(false);
      await loadMemories();
    } catch (err: any) {
      setFormError(err.message || 'Failed to save memory.');
    } finally {
      setIsSaving(false);
    }
  };

  const handleDelete = async (memoryId: string) => {
    if (!window.confirm('Are you sure you want to delete this memory? It will be excluded from all future interactions.')) {
      return;
    }
    try {
      await apiService.deleteMemory(employee.id, memoryId);
      setStatusMessage('Memory deleted.');
      await loadMemories();
    } catch (err: any) {
      alert(`Failed to delete memory: ${err.message}`);
    }
  };

  const handleArchive = async (memoryId: string) => {
    try {
      await apiService.updateMemory(employee.id, memoryId, { status: 'ARCHIVED' });
      setStatusMessage('Memory archived.');
      await loadMemories();
    } catch (err: any) {
      alert(`Failed to archive memory: ${err.message}`);
    }
  };

  const handleCleanupExpired = async () => {
    try {
      const res = await apiService.cleanupMemories(employee.id);
      setStatusMessage(res.message);
      await loadMemories();
    } catch (err: any) {
      alert(`Cleanup failed: ${err.message}`);
    }
  };

  const filteredMemories = memories.filter((m) => {
    const matchesSearch = searchQuery
      ? m.content.toLowerCase().includes(searchQuery.toLowerCase())
      : true;
    const matchesType = filterType === 'ALL' || m.memory_type === filterType;
    return matchesSearch && matchesType;
  });

  return (
    <div className="memory-manager-overlay">
      <div className="memory-manager-panel">
        {/* Header */}
        <div className="memory-panel-header">
          <div className="memory-header-title">
            <Brain size={22} className="text-cyan" />
            <div>
              <h3>Learned Employee Memories</h3>
              <p className="memory-header-sub">
                Context and preferences learned for <strong>{employee.name}</strong> ({memories.length} active)
              </p>
            </div>
          </div>
          <div className="memory-header-actions">
            <button className="btn-secondary btn-sm" onClick={handleCleanupExpired} title="Archive expired memories">
              <Clock size={14} />
              <span>Cleanup Expired</span>
            </button>
            <button className="btn-primary btn-sm" onClick={handleOpenAddModal}>
              <Plus size={14} />
              <span>Add Memory</span>
            </button>
            <button className="btn-icon" onClick={onClose} title="Close">
              <X size={18} />
            </button>
          </div>
        </div>

        {statusMessage && (
          <div className="memory-status-alert">
            <Sparkles size={14} className="text-cyan" />
            <span>{statusMessage}</span>
          </div>
        )}

        {/* Search and Filters */}
        <div className="memory-controls-row">
          <div className="memory-search-box">
            <Search size={15} className="search-icon" />
            <input
              type="text"
              placeholder="Search learned memories..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
          <div className="memory-filter-pills">
            <button
              className={`filter-pill ${filterType === 'ALL' ? 'active' : ''}`}
              onClick={() => setFilterType('ALL')}
            >
              All ({memories.length})
            </button>
            <button
              className={`filter-pill ${filterType === 'USER_PREFERENCE' ? 'active' : ''}`}
              onClick={() => setFilterType('USER_PREFERENCE')}
            >
              Preferences
            </button>
            <button
              className={`filter-pill ${filterType === 'TASK_CONTEXT' ? 'active' : ''}`}
              onClick={() => setFilterType('TASK_CONTEXT')}
            >
              Task Context
            </button>
            <button
              className={`filter-pill ${filterType === 'EXPLICIT_MEMORY' ? 'active' : ''}`}
              onClick={() => setFilterType('EXPLICIT_MEMORY')}
            >
              Explicit
            </button>
          </div>
        </div>

        {/* Memories List */}
        <div className="memory-cards-container">
          {isLoading ? (
            <div className="messages-loading">
              <RefreshCw size={20} className="spin-animation text-cyan" />
              <span>Loading memories...</span>
            </div>
          ) : filteredMemories.length === 0 ? (
            <div className="empty-memory-state">
              <Brain size={36} className="text-muted" />
              <p>No learned memories match your filter criteria.</p>
              <button className="btn-secondary btn-sm" onClick={handleOpenAddModal}>
                <Plus size={14} />
                <span>Add an Explicit Memory</span>
              </button>
            </div>
          ) : (
            <div className="memory-grid">
              {filteredMemories.map((mem) => (
                <div key={mem.id} className="memory-card">
                  <div className="memory-card-top">
                    <span className={`memory-type-badge type-${mem.memory_type.toLowerCase()}`}>
                      {mem.memory_type.replace('_', ' ')}
                    </span>
                    <div className="memory-card-actions">
                      <button className="btn-icon-xs" onClick={() => handleOpenEditModal(mem)} title="Edit memory">
                        <Edit2 size={13} />
                      </button>
                      <button className="btn-icon-xs" onClick={() => handleArchive(mem.id)} title="Archive memory">
                        <Archive size={13} />
                      </button>
                      <button className="btn-icon-xs text-danger" onClick={() => handleDelete(mem.id)} title="Delete memory">
                        <Trash2 size={13} />
                      </button>
                    </div>
                  </div>

                  <p className="memory-content-text">{mem.content}</p>

                  <div className="memory-meta-footer">
                    <div className="memory-meta-left">
                      <span className="memory-stat">Imp: {(mem.importance * 100).toFixed(0)}%</span>
                      <span className="memory-stat">Conf: {(mem.confidence * 100).toFixed(0)}%</span>
                    </div>
                    <span className="memory-date">
                      {new Date(mem.created_at).toLocaleDateString([], { month: 'short', day: 'numeric' })}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Create / Edit Memory Modal */}
        {isModalOpen && (
          <div className="memory-modal-overlay">
            <div className="memory-modal-content">
              <div className="modal-header">
                <h4>{editingMemory ? 'Edit Memory' : 'Create Explicit Memory'}</h4>
                <button className="btn-icon" onClick={() => setIsModalOpen(false)}>
                  <X size={16} />
                </button>
              </div>

              {formError && (
                <div className="modal-error-alert">
                  <AlertCircle size={15} />
                  <span>{formError}</span>
                </div>
              )}

              <form onSubmit={handleSaveMemory} className="memory-form">
                <div className="form-group">
                  <label>Memory Statement / Fact *</label>
                  <textarea
                    rows={3}
                    placeholder="e.g. User prefers concise bullet-point responses."
                    value={formContent}
                    onChange={(e) => setFormContent(e.target.value)}
                    required
                  />
                  <span className="form-help-text">Credentials, API keys, and passwords will be automatically rejected.</span>
                </div>

                <div className="form-row">
                  <div className="form-group">
                    <label>Memory Type</label>
                    <select
                      value={formType}
                      onChange={(e) => setFormType(e.target.value as MemoryType)}
                    >
                      <option value="USER_PREFERENCE">User Preference</option>
                      <option value="TASK_CONTEXT">Task Context</option>
                      <option value="EXPLICIT_MEMORY">Explicit Memory</option>
                    </select>
                  </div>

                  <div className="form-group">
                    <label>Priority Weight (Importance: {(formImportance * 100).toFixed(0)}%)</label>
                    <input
                      type="range"
                      min="0.1"
                      max="1.0"
                      step="0.05"
                      value={formImportance}
                      onChange={(e) => setFormImportance(parseFloat(e.target.value))}
                    />
                  </div>
                </div>

                <div className="modal-actions-row">
                  <button
                    type="button"
                    className="btn-secondary"
                    onClick={() => setIsModalOpen(false)}
                    disabled={isSaving}
                  >
                    Cancel
                  </button>
                  <button type="submit" className="btn-primary" disabled={isSaving}>
                    {isSaving ? <RefreshCw size={14} className="spin-animation" /> : <Check size={14} />}
                    <span>{editingMemory ? 'Save Changes' : 'Create Memory'}</span>
                  </button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
