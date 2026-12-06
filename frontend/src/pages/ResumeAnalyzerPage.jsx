import React from 'react';
import { Navbar } from '../components/common/Navbar';
import { FileCheck2, Upload, AlertCircle, CheckCircle, Sparkles } from 'lucide-react';

export const ResumeAnalyzerPage = () => {
  return (
    <>
      <Navbar title="AI Resume Analyzer" />
      <div className="page-container">
        <div className="card" style={{ maxWidth: '800px', margin: '0 auto', textAlign: 'center', padding: '40px 24px' }}>
          <div
            style={{
              width: '56px',
              height: '56px',
              borderRadius: 'var(--radius-lg)',
              backgroundColor: 'var(--brand-primary-light)',
              color: 'var(--brand-primary)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              margin: '0 auto 16px auto',
            }}
          >
            <FileCheck2 size={28} />
          </div>
          <h2 style={{ fontSize: '20px', fontWeight: 700, marginBottom: '8px' }}>Upload Your Resume for ATS Analysis</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '14px', marginBottom: '24px', maxWidth: '520px', margin: '0 auto 24px auto' }}>
            Our analyzer extracts key skills, checks alignment with your target placement role, highlights missing keywords, and generates custom mock interview questions.
          </p>

          <div
            style={{
              border: '2px dashed var(--border-base)',
              borderRadius: 'var(--radius-lg)',
              padding: '32px',
              backgroundColor: 'var(--bg-surface-muted)',
              cursor: 'pointer',
              marginBottom: '24px',
            }}
          >
            <Upload size={32} style={{ color: 'var(--brand-primary)', margin: '0 auto 12px auto' }} />
            <div style={{ fontSize: '15px', fontWeight: 600 }}>Select or drop resume file here</div>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '4px' }}>PDF or DOCX format (max 10MB)</div>
          </div>

          <button className="btn btn-primary btn-lg" disabled>
            Analyze Resume <Sparkles size={16} />
          </button>
        </div>
      </div>
    </>
  );
};
