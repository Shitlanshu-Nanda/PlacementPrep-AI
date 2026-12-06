import React, { useState, useEffect, useRef } from 'react';
import { Navbar } from '../components/common/Navbar';
import { CitationPill } from '../components/common/CitationPill';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { Upload, Send, FileText, Trash2, Sparkles, BookOpen } from 'lucide-react';
import { documentsAPI, ragAPI } from '../services/api';

/** Format bytes to human-readable string */
const formatBytes = (bytes) => {
  if (!bytes) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1048576) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1048576).toFixed(1)} MB`;
};

/** Inline error banner */
const ErrorBanner = ({ message, onDismiss }) => {
  if (!message) return null;
  return (
    <div
      style={{
        backgroundColor: 'var(--status-danger-bg)',
        color: 'var(--status-danger)',
        padding: '8px 12px',
        borderRadius: 'var(--radius-sm)',
        fontSize: '13px',
        marginBottom: '12px',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: '8px',
      }}
    >
      <span>{message}</span>
      {onDismiss && (
        <button
          onClick={onDismiss}
          style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'inherit', fontWeight: 700, lineHeight: 1 }}
          aria-label="Dismiss error"
        >
          ×
        </button>
      )}
    </div>
  );
};

export const DocumentAssistantPage = () => {
  // source_mode matches backend values exactly: my_docs | placement_lib | both
  const [retrievalMode, setRetrievalMode] = useState('both');

  const [documents, setDocuments] = useState([]);
  const [commonCount, setCommonCount] = useState(0);
  const [loadingDocs, setLoadingDocs] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const [uploadError, setUploadError] = useState('');
  const [deleteError, setDeleteError] = useState('');

  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content:
        'Hello! I am your PlacementPrep Dual RAG Assistant. I can search through your private uploaded materials, our verified placement knowledge base, or combine both to give grounded answers with citations.',
      citations: [],
    },
  ]);
  const [input, setInput] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [loadingChat, setLoadingChat] = useState(false);
  const [chatError, setChatError] = useState('');

  const fileInputRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Load personal documents and common library count on mount
  useEffect(() => {
    const loadDocs = async () => {
      setLoadingDocs(true);
      try {
        const [personal, common] = await Promise.all([
          documentsAPI.listPersonal(),
          documentsAPI.listCommon(),
        ]);
        const personalDocs = Array.isArray(personal?.items)
    ? personal.items
    : [];

setDocuments(personalDocs);

const commonDocs = Array.isArray(common?.items)
    ? common.items
    : [];
      setCommonCount(Array.isArray(commonDocs) ? commonDocs.length : 0);
      } catch (err) {
        console.error('Failed to load documents:', err);
      } finally {
        setLoadingDocs(false);
      }
    };
    loadDocs();
  }, []);

  // Auto-scroll messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const refreshPersonalDocs = async () => {
    try {
      const personal = await documentsAPI.listPersonal();
      setDocuments(
        Array.isArray(personal?.items) ? personal.items : []
      );
    } catch (err) {
      console.error('Failed to refresh documents:', err);
    }
  };

  const handleFileUpload = async (file) => {
    if (!file) return;
    const allowedTypes = ['.pdf', '.docx', '.txt'];
    const ext = '.' + file.name.split('.').pop().toLowerCase();
    if (!allowedTypes.includes(ext)) {
      setUploadError(`Unsupported file type "${ext}". Allowed: PDF, DOCX, TXT.`);
      return;
    }
    if (file.size > 15 * 1024 * 1024) {
      setUploadError('File exceeds 15 MB size limit.');
      return;
    }
    setUploadError('');
    setUploading(true);
    try {
      await documentsAPI.uploadPersonal(file);
      await refreshPersonalDocs();
    } catch (err) {
      setUploadError(err.message || 'Upload failed. Please try again.');
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleFileInputChange = (e) => {
    const file = e.target.files[0];
    if (file) handleFileUpload(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFileUpload(file);
  };

  const handleDelete = async (docId) => {
    setDeleteError('');
    try {
      await documentsAPI.deletePersonal(docId);
      setDocuments((prev) => prev.filter((d) => d.id !== docId));
    } catch (err) {
      setDeleteError(err.message || 'Delete failed.');
    }
  };

  const handleSend = async (e) => {
    e.preventDefault();
    const query = input.trim();
    if (!query || loadingChat) return;

    setInput('');
    setChatError('');
    setMessages((prev) => [...prev, { role: 'user', content: query, citations: [] }]);
    setLoadingChat(true);

    try {
      const data = await ragAPI.chat(query, sessionId, retrievalMode, 4);
      // Persist session for conversation continuity
      if (data.session_id && !sessionId) {
        setSessionId(data.session_id);
      }
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: data.answer,
          citations: data.citations || [],
        },
      ]);
    } catch (err) {
      setChatError(err.message || 'Failed to get a response. Please try again.');
      // Remove the optimistically added user message on hard failure
    } finally {
      setLoadingChat(false);
    }
  };

  const modeLabels = {
    my_docs: 'My Documents',
    placement_lib: 'Placement Knowledge',
    both: 'Both Sources Combined',
  };

  return (
    <>
      <Navbar title="AI Document Assistant" />
      <div
        className="page-container"
        style={{ display: 'flex', gap: 'var(--space-6)', height: 'calc(100vh - 110px)' }}
      >
        {/* ── Left Panel: Document Manager ── */}
        <div
          className="card"
          style={{
            width: '320px',
            display: 'flex',
            flexDirection: 'column',
            flexShrink: 0,
            padding: 'var(--space-4)',
          }}
        >
          <div className="card-header" style={{ marginBottom: '12px' }}>
            <span className="card-title" style={{ fontSize: '15px' }}>
              Knowledge Sources
            </span>
          </div>

          {/* ── Retrieval Mode Selector ── */}
          <div style={{ marginBottom: '16px' }}>
            <label className="form-label" style={{ fontSize: '12px' }}>
              Retrieval Scope
            </label>
            <div className="segmented-control" style={{ width: '100%', display: 'flex' }}>
              {['my_docs', 'placement_lib', 'both'].map((mode) => (
                <button
                  key={mode}
                  type="button"
                  className={`segmented-option ${retrievalMode === mode ? 'active' : ''}`}
                  style={{ flex: 1, textAlign: 'center', fontSize: '11px' }}
                  onClick={() => setRetrievalMode(mode)}
                >
                  {mode === 'my_docs' ? 'Mine' : mode === 'placement_lib' ? 'Library' : 'Both'}
                </button>
              ))}
            </div>
          </div>

          {/* ── Upload Dropzone ── */}
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.docx,.txt"
            style={{ display: 'none' }}
            onChange={handleFileInputChange}
          />
          <div
            style={{
              border: `2px dashed ${dragOver ? 'var(--brand-primary)' : 'var(--border-base)'}`,
              borderRadius: 'var(--radius-md)',
              padding: '16px',
              textAlign: 'center',
              backgroundColor: dragOver ? 'var(--brand-primary-light)' : 'var(--bg-surface-muted)',
              marginBottom: '8px',
              cursor: uploading ? 'not-allowed' : 'pointer',
              transition: 'border-color 0.15s, background-color 0.15s',
            }}
            onClick={() => !uploading && fileInputRef.current?.click()}
            onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleDrop}
          >
            {uploading ? (
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '6px' }}>
                <LoadingSpinner size={22} />
                <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Uploading…</div>
              </div>
            ) : (
              <>
                <Upload size={22} style={{ color: 'var(--brand-primary)', margin: '0 auto 6px auto' }} />
                <div style={{ fontSize: '13px', fontWeight: 600 }}>
                  {dragOver ? 'Drop to upload' : 'Upload Material'}
                </div>
                <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                  PDF, DOCX, TXT · max 15 MB
                </div>
              </>
            )}
          </div>

          <ErrorBanner message={uploadError} onDismiss={() => setUploadError('')} />
          <ErrorBanner message={deleteError} onDismiss={() => setDeleteError('')} />

          {/* ── Common Library Badge ── */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              fontSize: '12px',
              color: 'var(--text-secondary)',
              marginBottom: '10px',
            }}
          >
            <BookOpen size={13} style={{ color: 'var(--status-success)' }} />
            <span>
              Placement Library: <strong>{commonCount}</strong> resources
            </span>
          </div>

          {/* ── Personal Documents List ── */}
          <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
            My Indexed Documents ({documents.length})
          </div>

          <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {loadingDocs ? (
              <div style={{ display: 'flex', justifyContent: 'center', padding: '24px 0' }}>
                <LoadingSpinner size={24} />
              </div>
            ) : documents.length === 0 ? (
              <div style={{ textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px', padding: '24px 0' }}>
                No personal documents uploaded yet.
              </div>
            ) : (
              documents.map((doc) => (
                <div
                  key={doc.id}
                  style={{
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: '8px',
                    padding: '8px 10px',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--border-base)',
                    backgroundColor: 'var(--bg-surface-muted)',
                  }}
                >
                  <FileText size={14} style={{ color: 'var(--brand-primary)', flexShrink: 0, marginTop: '2px' }} />
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div
                      style={{
                        fontSize: '12px',
                        fontWeight: 600,
                        color: 'var(--text-primary)',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap',
                      }}
                      title={doc.filename}
                    >
                      {doc.filename}
                    </div>
                    <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                      {formatBytes(doc.file_size)}
                      {doc.chunk_count != null ? ` · ${doc.chunk_count} chunks` : ''}
                    </div>
                  </div>
                  <button
                    className="btn-icon"
                    onClick={() => handleDelete(doc.id)}
                    aria-label={`Delete ${doc.filename}`}
                    style={{ flexShrink: 0 }}
                  >
                    <Trash2 size={13} />
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        {/* ── Right Panel: Chat ── */}
        <div
          className="card"
          style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: 'var(--space-5)' }}
        >
          {/* Chat Header */}
          <div
            style={{
              paddingBottom: '12px',
              borderBottom: '1px solid var(--border-base)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Sparkles size={16} style={{ color: 'var(--brand-primary)' }} />
              <span style={{ fontSize: '14px', fontWeight: 600 }}>
                Querying Mode:{' '}
                <strong style={{ color: 'var(--brand-primary)' }}>
                  {modeLabels[retrievalMode]}
                </strong>
              </span>
            </div>
          </div>

          {/* Messages Stream */}
          <div
            style={{
              flex: 1,
              overflowY: 'auto',
              padding: '16px 0',
              display: 'flex',
              flexDirection: 'column',
              gap: '16px',
            }}
          >
            {messages.map((msg, i) => (
              <div
                key={i}
                style={{
                  alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
                  maxWidth: '82%',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '6px',
                }}
              >
                <div
                  style={{
                    backgroundColor:
                      msg.role === 'user' ? 'var(--brand-primary)' : 'var(--bg-surface-muted)',
                    color: msg.role === 'user' ? '#ffffff' : 'var(--text-primary)',
                    padding: '12px 16px',
                    borderRadius: 'var(--radius-lg)',
                    fontSize: '14px',
                    lineHeight: '1.6',
                    border: msg.role === 'user' ? 'none' : '1px solid var(--border-base)',
                    whiteSpace: 'pre-wrap',
                  }}
                >
                  {msg.content}
                </div>

                {/* Citation pills */}
                {msg.citations && msg.citations.length > 0 && (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px', marginTop: '4px' }}>
                    {msg.citations.map((c, ci) => (
                      <CitationPill key={ci} citation={c} />
                    ))}
                  </div>
                )}
              </div>
            ))}

            {/* Loading indicator while waiting for response */}
            {loadingChat && (
              <div style={{ alignSelf: 'flex-start', display: 'flex', alignItems: 'center', gap: '10px' }}>
                <LoadingSpinner size={18} />
                <span style={{ fontSize: '13px', color: 'var(--text-muted)' }}>
                  Retrieving from {modeLabels[retrievalMode]}…
                </span>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Chat Error */}
          {chatError && (
            <ErrorBanner message={chatError} onDismiss={() => setChatError('')} />
          )}

          {/* Chat Input Bar */}
          <form
            onSubmit={handleSend}
            style={{
              display: 'flex',
              gap: '8px',
              paddingTop: '12px',
              borderTop: '1px solid var(--border-base)',
            }}
          >
            <input
              type="text"
              className="form-input"
              placeholder={`Ask about ${modeLabels[retrievalMode].toLowerCase()}…`}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loadingChat}
              style={{ flex: 1 }}
            />
            <button
              type="submit"
              className="btn btn-primary"
              disabled={loadingChat || !input.trim()}
              aria-label="Send message"
            >
              {loadingChat ? <LoadingSpinner size={16} /> : <Send size={16} />}
            </button>
          </form>
        </div>
      </div>
    </>
  );
};
