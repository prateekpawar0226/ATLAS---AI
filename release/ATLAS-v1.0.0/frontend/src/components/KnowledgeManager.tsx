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
} from 'lucide-react';
import { Employee, Document, KnowledgeSearchResult } from '../types';
import { apiService } from '../services/api';

interface KnowledgeManagerProps {
  employee: Employee;
  isOpen: boolean;
  onClose: () => void;
  onDocumentChange?: () => void;
}

export const KnowledgeManager: React.FC<KnowledgeManagerProps> = ({
  employee,
  isOpen,
  onClose,
  onDocumentChange,
}) => {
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

  const fetchDocuments = async () => {
    try {
      setLoading(true);
      setError(null);
      const docs = await apiService.listDocuments(employee.id);
      setDocuments(docs);
    } catch (err: any) {
      setError(err.message || 'Failed to load knowledge documents.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      fetchDocuments();
      setSelectedFile(null);
      setSearchResults([]);
      setSearched(false);
      setSearchQuery('');
    }
  }, [isOpen, employee.id]);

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
      await apiService.uploadDocument(employee.id, selectedFile);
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
    if (!window.confirm(`Are you sure you want to delete '${filename}'?`)) return;

    try {
      setError(null);
      await apiService.deleteDocument(employee.id, documentId);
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
      const res = await apiService.searchKnowledge(employee.id, searchQuery.trim(), 4);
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

  if (!isOpen) return null;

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
                Scoped reference material for <strong>{employee.name}</strong> ({employee.role})
              </p>
            </div>
          </div>
          <button className="btn-icon" onClick={onClose} aria-label="Close modal">
            <X size={18} />
          </button>
        </div>

        {error && (
          <div className="modal-error-banner">
            <AlertCircle size={16} />
            <span>{error}</span>
          </div>
        )}

        <div className="knowledge-body-layout">
          {/* Section 1: Upload Zone */}
          <div className="knowledge-section">
            <div className="section-title-row">
              <h4>
                <Upload size={16} className="text-cyan" /> Upload Company Knowledge
              </h4>
              <span className="text-muted text-xs">Supported: PDF, TXT, MD (Max 10MB)</span>
            </div>

            <form onSubmit={handleUpload} className="upload-dropzone">
              <input
                type="file"
                id="doc-upload-input"
                accept=".pdf,.txt,.md,.markdown"
                onChange={handleFileChange}
                disabled={uploading || employee.status === 'archived'}
                className="file-input-hidden"
              />
              <label htmlFor="doc-upload-input" className="file-input-label">
                <FileText size={24} className={selectedFile ? "text-cyan" : "text-muted"} />
                <span className="file-name-preview">
                  {selectedFile ? selectedFile.name : "Click to select or drop a file"}
                </span>
                {selectedFile && (
                  <span className="file-size-preview">({formatFileSize(selectedFile.size)})</span>
                )}
              </label>

              <button
                type="submit"
                className="btn-primary btn-upload-submit"
                disabled={!selectedFile || uploading || employee.status === 'archived'}
              >
                {uploading ? (
                  <>
                    <Loader2 size={16} className="animate-spin" /> Ingesting & Embedding...
                  </>
                ) : (
                  <>
                    <Upload size={16} /> Ingest Document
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
              >
                Refresh
              </button>
            </div>

            {loading ? (
              <div className="loading-state-box">
                <Loader2 size={20} className="animate-spin text-cyan" />
                <span>Loading documents...</span>
              </div>
            ) : documents.length === 0 ? (
              <div className="empty-docs-box">
                <p>No knowledge documents uploaded yet for this employee.</p>
                <span className="text-muted text-xs">
                  Upload PDF handbooks, policy guides, or notes to enable grounded RAG reasoning.
                </span>
              </div>
            ) : (
              <div className="docs-table-wrapper">
                <table className="docs-table">
                  <thead>
                    <tr>
                      <th>Document</th>
                      <th>Size</th>
                      <th>Status</th>
                      <th>Chunks</th>
                      <th>Uploaded</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {documents.map((doc) => (
                      <tr key={doc.id}>
                        <td className="doc-name-cell">
                          <FileText size={15} className="text-cyan mr-1" />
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
                        <td className="text-xs">{doc.chunk_count}</td>
                        <td className="text-muted text-xs">
                          {new Date(doc.created_at).toLocaleDateString()}
                        </td>
                        <td>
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
                <Sparkles size={16} className="text-cyan" /> Semantic Search Tester
              </h4>
              <span className="text-muted text-xs">Test vector retrieval & similarity ranking</span>
            </div>

            <form onSubmit={handleSearch} className="search-form-row">
              <div className="search-input-field">
                <Search size={16} className="search-prefix-icon" />
                <input
                  type="text"
                  placeholder="Ask or search employee knowledge (e.g. 'What is the vacation policy?')"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="search-input-box"
                />
              </div>
              <button
                type="submit"
                className="btn-secondary btn-search-submit"
                disabled={searching || !searchQuery.trim()}
              >
                {searching ? <Loader2 size={14} className="animate-spin" /> : 'Search'}
              </button>
            </form>

            {searched && (
              <div className="search-results-tray">
                {searchResults.length === 0 ? (
                  <p className="no-results-text">
                    No relevant chunks retrieved above similarity threshold.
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

        <div className="modal-footer">
          <button className="btn-secondary" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
};
