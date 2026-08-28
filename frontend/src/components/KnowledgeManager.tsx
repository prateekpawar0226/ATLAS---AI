import React, { useState, useEffect } from 'react';
import {
  BookOpen,
  Upload,
  Trash2,
  Search,
  FileText,
  AlertCircle,
  CheckCircle2,
  Loader2,
  X,
  Layers,
  Sparkles,
  Database,
  ShieldCheck,
  RefreshCw,
  Cpu,
} from 'lucide-react';
import { Employee, Document, KnowledgeSearchResult } from '../types';
import { apiService } from '../services/api';

export interface KnowledgeManagerProps {
  employees?: Employee[];
  employee?: Employee | null;
  selectedEmployee?: Employee | null;
  onSelectEmployee?: (emp: Employee) => void;
  isOpen?: boolean;
  isModal?: boolean;
  onClose?: () => void;
  onDocumentChange?: () => void;
}

export const KnowledgeManager: React.FC<KnowledgeManagerProps> = ({
  employees = [],
  employee: propEmployee,
  selectedEmployee: propSelectedEmployee,
  onSelectEmployee,
  isOpen = true,
  isModal = false,
  onClose,
  onDocumentChange,
}) => {
  // Determine the active employee
  const currentEmployee: Employee =
    propEmployee ||
    propSelectedEmployee ||
    (employees.length > 0
      ? employees[0]
      : ({
          id: 'demo-emp-sophia-001',
          name: 'Sophia Vance',
          role: 'Principal Research & Strategy Analyst',
          avatar: 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?w=150',
          status: 'idle',
        } as unknown as Employee));

  const [activeEmployeeId, setActiveEmployeeId] = useState<string>(currentEmployee.id);
  const activeEmployee = employees.find((e) => e.id === activeEmployeeId) || currentEmployee;

  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  // Search state
  const [searchQuery, setSearchQuery] = useState('');
  const [searching, setSearching] = useState(false);
  const [searchResults, setSearchResults] = useState<KnowledgeSearchResult[]>([]);
  const [searched, setSearched] = useState(false);

  // Sync if prop changes
  useEffect(() => {
    if (propEmployee?.id) {
      setActiveEmployeeId(propEmployee.id);
    } else if (propSelectedEmployee?.id) {
      setActiveEmployeeId(propSelectedEmployee.id);
    }
  }, [propEmployee?.id, propSelectedEmployee?.id]);

  const fetchDocuments = async () => {
    try {
      setLoading(true);
      setError(null);
      const docs = await apiService.listDocuments(activeEmployee.id);
      setDocuments(docs);
    } catch (err: any) {
      setError(err.message || 'Failed to load knowledge documents.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!isModal || isOpen) {
      fetchDocuments();
      setSelectedFile(null);
      setSearchResults([]);
      setSearched(false);
      setSearchQuery('');
    }
  }, [isOpen, activeEmployee.id, isModal]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
      setError(null);
    }
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;

    try {
      setUploading(true);
      setError(null);
      await apiService.uploadDocument(activeEmployee.id, selectedFile);
      setSelectedFile(null);
      await fetchDocuments();
      if (onDocumentChange) onDocumentChange();
    } catch (err: any) {
      setError(err.message || 'Failed to upload document.');
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (documentId: string, filename: string) => {
    if (!window.confirm(`Are you sure you want to delete '${filename}' from vector memory?`)) return;

    try {
      setError(null);
      await apiService.deleteDocument(activeEmployee.id, documentId);
      await fetchDocuments();
      if (onDocumentChange) onDocumentChange();
    } catch (err: any) {
      setError(err.message || 'Failed to delete document.');
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    try {
      setSearching(true);
      setSearched(true);
      const res = await apiService.searchKnowledge(activeEmployee.id, searchQuery.trim(), 4);
      setSearchResults(res.results);
    } catch (err: any) {
      setError(err.message || 'Knowledge search failed.');
    } finally {
      setSearching(false);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const handleSelectEmployee = (empId: string) => {
    setActiveEmployeeId(empId);
    const target = employees.find((e) => e.id === empId);
    if (target && onSelectEmployee) {
      onSelectEmployee(target);
    }
  };

  // If used as a modal and closed, return null
  if (isModal && !isOpen) return null;

  // The main core knowledge content panels
  const renderKnowledgeContent = () => (
    <div className="knowledge-body-layout">
      {error && (
        <div className="modal-error-banner">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {/* Quick Stats Grid */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1rem',
          marginBottom: '0.5rem',
        }}
      >
        <div
          style={{
            background: '#ffffff',
            border: '1px solid #e0e3e7',
            borderRadius: '12px',
            padding: '1rem 1.25rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.85rem',
          }}
        >
          <div
            style={{
              width: '40px',
              height: '40px',
              borderRadius: '10px',
              background: '#e0f2fe',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#0284c7',
            }}
          >
            <BookOpen size={20} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#5f6368', textTransform: 'uppercase' }}>
              Vector Documents
            </div>
            <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#202124' }}>
              {documents.length} Files
            </div>
          </div>
        </div>

        <div
          style={{
            background: '#ffffff',
            border: '1px solid #e0e3e7',
            borderRadius: '12px',
            padding: '1rem 1.25rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.85rem',
          }}
        >
          <div
            style={{
              width: '40px',
              height: '40px',
              borderRadius: '10px',
              background: '#e8f0fe',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#1a73e8',
            }}
          >
            <Database size={20} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#5f6368', textTransform: 'uppercase' }}>
              Indexed Chunks
            </div>
            <div style={{ fontSize: '1.25rem', fontWeight: 800, color: '#202124' }}>
              {documents.reduce((acc, d) => acc + (d.chunk_count || 0), 0)} Chunks
            </div>
          </div>
        </div>

        <div
          style={{
            background: '#ffffff',
            border: '1px solid #e0e3e7',
            borderRadius: '12px',
            padding: '1rem 1.25rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.85rem',
          }}
        >
          <div
            style={{
              width: '40px',
              height: '40px',
              borderRadius: '10px',
              background: '#ecfdf5',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#059669',
            }}
          >
            <Cpu size={20} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#5f6368', textTransform: 'uppercase' }}>
              Embedding Model
            </div>
            <div style={{ fontSize: '1rem', fontWeight: 800, color: '#202124' }}>
              text-embedding-3
            </div>
          </div>
        </div>

        <div
          style={{
            background: '#ffffff',
            border: '1px solid #e0e3e7',
            borderRadius: '12px',
            padding: '1rem 1.25rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.85rem',
          }}
        >
          <div
            style={{
              width: '40px',
              height: '40px',
              borderRadius: '10px',
              background: '#fef3c7',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#d97706',
            }}
          >
            <ShieldCheck size={20} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#5f6368', textTransform: 'uppercase' }}>
              Tenant Isolation
            </div>
            <div style={{ fontSize: '1rem', fontWeight: 800, color: '#202124' }}>
              Cryptographic
            </div>
          </div>
        </div>
      </div>

      {/* Section 1: Ingest New Document */}
      <div className="knowledge-section">
        <div className="section-title-row">
          <h4>
            <Upload size={16} className="text-cyan" /> Ingest New Document
          </h4>
          <span className="text-muted text-xs">Supports PDF, TXT, MD & Markdown (up to 10 MB)</span>
        </div>

        <form onSubmit={handleUpload} className="upload-dropzone">
          <input
            type="file"
            id="doc-upload-input"
            accept=".pdf,.txt,.md,.markdown"
            onChange={handleFileChange}
            disabled={uploading || activeEmployee.status === 'archived'}
            className="file-input-hidden"
          />
          <label htmlFor="doc-upload-input" className="file-input-label">
            <FileText size={22} className={selectedFile ? 'text-cyan' : 'text-muted'} />
            <span className="file-name-preview">
              {selectedFile ? selectedFile.name : 'Click or drop a PDF / Handbook here to index'}
            </span>
            {selectedFile && (
              <span className="file-size-preview">({formatFileSize(selectedFile.size)})</span>
            )}
          </label>

          <button
            type="submit"
            className="btn-primary btn-upload-submit"
            disabled={!selectedFile || uploading || activeEmployee.status === 'archived'}
          >
            {uploading ? (
              <>
                <Loader2 size={16} className="animate-spin" /> Ingesting & Embedding...
              </>
            ) : (
              <>
                <Upload size={16} /> Ingest & Vectorize
              </>
            )}
          </button>
        </form>
      </div>

      {/* Section 2: Ingested Documents List */}
      <div className="knowledge-section">
        <div className="section-title-row">
          <h4>
            <Layers size={16} className="text-cyan" /> Ingested Documents ({documents.length})
          </h4>
          <button
            className="btn-link-xs"
            onClick={fetchDocuments}
            disabled={loading}
            style={{ display: 'flex', alignItems: 'center', gap: '4px' }}
          >
            <RefreshCw size={12} className={loading ? 'spin-animation' : ''} />
            <span>Refresh</span>
          </button>
        </div>

        {loading ? (
          <div className="loading-state-box">
            <Loader2 size={20} className="animate-spin text-cyan" />
            <span>Loading vectorized documents...</span>
          </div>
        ) : documents.length === 0 ? (
          <div className="empty-docs-box">
            <BookOpen size={36} color="#9aa0a6" style={{ marginBottom: '8px' }} />
            <p style={{ fontWeight: 600, color: '#3c4043', margin: 0 }}>
              No knowledge documents uploaded yet for {activeEmployee.name}.
            </p>
            <span className="text-muted text-xs">
              Upload PDF handbooks, security policies, or operational playbooks to enable grounded RAG reasoning.
            </span>
          </div>
        ) : (
          <div className="docs-table-wrapper">
            <table className="docs-table">
              <thead>
                <tr>
                  <th>Document Name</th>
                  <th>File Size</th>
                  <th>Status</th>
                  <th>Vector Chunks</th>
                  <th>Ingestion Date</th>
                  <th style={{ textAlign: 'right' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {documents.map((doc) => (
                  <tr key={doc.id}>
                    <td className="doc-name-cell">
                      <FileText size={16} className="text-cyan mr-1" />
                      <span title={doc.original_filename} className="doc-name-text">
                        {doc.original_filename}
                      </span>
                    </td>
                    <td className="text-muted text-xs">{formatFileSize(doc.file_size)}</td>
                    <td>
                      {doc.status === 'ready' && (
                        <span className="badge-status-pill badge-ready">
                          <CheckCircle2 size={12} /> Ready
                        </span>
                      )}
                      {doc.status === 'processing' && (
                        <span className="badge-status-pill badge-processing">
                          <Loader2 size={12} className="animate-spin" /> Indexing
                        </span>
                      )}
                      {doc.status === 'failed' && (
                        <span
                          className="badge-status-pill badge-failed"
                          title={doc.processing_error || 'Processing failed'}
                        >
                          <AlertCircle size={12} /> Failed
                        </span>
                      )}
                      {doc.status === 'uploaded' && (
                        <span className="badge-status-pill badge-uploaded">Uploaded</span>
                      )}
                    </td>
                    <td className="text-xs" style={{ fontWeight: 600, color: '#1a73e8' }}>
                      {doc.chunk_count} chunks
                    </td>
                    <td className="text-muted text-xs">
                      {new Date(doc.created_at).toLocaleDateString()}
                    </td>
                    <td style={{ textAlign: 'right' }}>
                      <button
                        className="btn-icon-danger"
                        title="Delete document"
                        onClick={() => handleDelete(doc.id, doc.original_filename)}
                      >
                        <Trash2 size={14} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Section 3: Semantic Search Evaluation Tester */}
      <div className="knowledge-section">
        <div className="section-title-row">
          <h4>
            <Sparkles size={16} className="text-cyan" /> Live Semantic Search & RAG Tester
          </h4>
          <span className="text-muted text-xs">Test vector retrieval & similarity ranking against {activeEmployee.name}&apos;s corpus</span>
        </div>

        <form onSubmit={handleSearch} className="search-form-row">
          <div className="search-input-field">
            <Search size={16} className="search-prefix-icon" />
            <input
              type="text"
              placeholder={`Ask or search knowledge (e.g. 'What is the SOC 2 policy for ${activeEmployee.name}?')`}
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="search-input-box"
            />
          </div>
          <button
            type="submit"
            className="btn-primary btn-search-submit"
            disabled={searching || !searchQuery.trim()}
          >
            {searching ? <Loader2 size={14} className="animate-spin" /> : 'Run Semantic Search'}
          </button>
        </form>

        {searched && (
          <div className="search-results-tray">
            {searchResults.length === 0 ? (
              <p className="no-results-text">
                No relevant vector chunks retrieved above similarity threshold.
              </p>
            ) : (
              <div className="search-results-list">
                {searchResults.map((res, i) => (
                  <div key={res.chunk_id} className="search-result-card">
                    <div className="result-header">
                      <span className="result-doc-name">
                        #{i + 1} {res.filename}
                        {res.page_number && ` (Page ${res.page_number})`}
                      </span>
                      <span className="similarity-badge">
                        {(res.similarity * 100).toFixed(1)}% match
                      </span>
                    </div>
                    <p className="result-content-preview">{res.content}</p>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );

  // If rendered as a standalone tab (Page Mode)
  if (!isModal) {
    return (
      <div className="task-center-container" style={{ maxWidth: '1440px', margin: '0 auto', width: '100%' }}>
        {/* Top Hero Banner */}
        <div className="task-hero-banner">
          <div className="hero-text">
            <div className="hero-badge">
              <Layers size={14} />
              <span>Enterprise RAG & Knowledge Subsystem</span>
            </div>
            <h2>Company Knowledge Base & Semantic Search</h2>
            <p>
              Multi-tenant vectorized document ingestion, chunking, 1536-dimensional vector embeddings, and RAG retrieval workbench.
            </p>
          </div>

          {/* Scope Selector */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
            {employees.length > 0 && (
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', background: '#ffffff', border: '1px solid #d0e1fd', borderRadius: '10px', padding: '0.4rem 0.75rem' }}>
                <span style={{ fontSize: '0.76rem', fontWeight: 700, color: '#5f6368', textTransform: 'uppercase' }}>
                  Employee Scope:
                </span>
                <select
                  value={activeEmployee.id}
                  onChange={(e) => handleSelectEmployee(e.target.value)}
                  className="task-select"
                  style={{ border: 'none', background: 'transparent', padding: '0.2rem 0.5rem', fontWeight: 600 }}
                >
                  {employees.map((emp) => (
                    <option key={emp.id} value={emp.id}>
                      {emp.name} ({emp.role})
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>
        </div>

        {renderKnowledgeContent()}
      </div>
    );
  }

  // If rendered as a popup Modal
  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div
        className="modal-content knowledge-modal-content"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-header">
          <div className="modal-title-group">
            <BookOpen size={20} className="text-cyan" />
            <div>
              <h3>Knowledge Base</h3>
              <p className="modal-subtitle">
                Scoped reference material for <strong>{activeEmployee.name}</strong> ({activeEmployee.role})
              </p>
            </div>
          </div>
          <button className="btn-icon" onClick={onClose} aria-label="Close modal">
            <X size={18} />
          </button>
        </div>

        {renderKnowledgeContent()}

        <div className="modal-footer">
          <button className="btn-secondary" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
