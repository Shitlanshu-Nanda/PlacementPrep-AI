import React, { useState } from 'react';
import { BookOpen, User, X } from 'lucide-react';

export const CitationPill = ({ citation }) => {
  const [isOpen, setIsOpen] = useState(false);
  // Backend schema: { filename, page_or_section, snippet, source_type }
  // source_type: 'personal' | 'common'
  const isPersonal = citation.source_type === 'personal';
  const displayName = citation.filename || 'Unknown Source';
  const location = citation.page_or_section || '';

  return (
    <>
      <button
        type="button"
        className={`citation-pill ${isPersonal ? 'personal' : 'common'}`}
        onClick={() => setIsOpen(true)}
        title={`Click to view citation excerpt from ${displayName}`}
      >
        {isPersonal ? <User size={12} /> : <BookOpen size={12} />}
        <span>
          {displayName}{location ? ` (${location})` : ''}
        </span>
      </button>

      {isOpen && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.45)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
            padding: '16px',
            backdropFilter: 'blur(3px)',
          }}
          onClick={() => setIsOpen(false)}
        >
          <div
            className="card"
            style={{
              maxWidth: '560px',
              width: '100%',
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-base)',
              boxShadow: 'var(--shadow-xl)',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="card-header">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <span className={`badge ${isPersonal ? 'badge-primary' : 'badge-success'}`}>
                  {isPersonal ? 'Personal Document' : 'Placement Knowledge'}
                </span>
                <span className="card-title" style={{ fontSize: '15px' }}>
                  {displayName}
                </span>
              </div>
              <button
                className="btn-icon"
                onClick={() => setIsOpen(false)}
                aria-label="Close citation"
              >
                <X size={16} />
              </button>
            </div>

            <div style={{ margin: '12px 0' }}>
              <div
                style={{
                  fontSize: '12px',
                  fontWeight: 600,
                  color: 'var(--text-muted)',
                  marginBottom: '6px',
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                }}
              >
                Verified Source Snippet{location ? ` • ${location}` : ''}
              </div>
              <div
                style={{
                  backgroundColor: 'var(--bg-surface-muted)',
                  padding: '12px 16px',
                  borderRadius: 'var(--radius-md)',
                  fontFamily: 'var(--font-mono)',
                  fontSize: '13px',
                  lineHeight: '1.6',
                  color: 'var(--text-primary)',
                  borderLeft: `3px solid var(--${isPersonal ? 'brand-primary' : 'status-success'})`,
                  maxHeight: '260px',
                  overflowY: 'auto',
                }}
              >
                {citation.snippet || 'No excerpt available for this reference.'}
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '16px' }}>
              <button className="btn btn-secondary btn-sm" onClick={() => setIsOpen(false)}>
                Dismiss
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
};
