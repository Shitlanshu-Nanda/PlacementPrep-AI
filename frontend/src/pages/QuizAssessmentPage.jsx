import React from 'react';
import { Navbar } from '../components/common/Navbar';
import { HelpCircle, Clock, Zap, ArrowRight, BookOpen, User } from 'lucide-react';

export const QuizAssessmentPage = () => {
  return (
    <>
      <Navbar title="AI Quiz & Assessment" />
      <div className="page-container">
        <div style={{ marginBottom: '24px' }}>
          <h2 style={{ fontSize: '20px', fontWeight: 700 }}>Generate Placement Assessment</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '14px', marginTop: '4px' }}>
            Generate targeted MCQ tests directly from your personal uploaded materials or verified placement archives.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: 'var(--space-5)' }}>
          <div className="card">
            <div className="card-header">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <User size={18} style={{ color: 'var(--brand-primary)' }} />
                <h3 className="card-title">Quiz from My Documents</h3>
              </div>
            </div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '13px', lineHeight: '1.6', marginBottom: '16px' }}>
              Test your understanding of uploaded lecture notes, past exams, or technical cheat sheets.
            </p>
            <button className="btn btn-primary btn-sm">Generate Test <ArrowRight size={14} /></button>
          </div>

          <div className="card">
            <div className="card-header">
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <BookOpen size={18} style={{ color: 'var(--status-success)' }} />
                <h3 className="card-title">Placement Knowledge Quiz</h3>
              </div>
            </div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '13px', lineHeight: '1.6', marginBottom: '16px' }}>
              Standard timed assessments across Operating Systems, DBMS, Computer Networks, and System Design.
            </p>
            <button className="btn btn-secondary btn-sm">Choose Topic <ArrowRight size={14} /></button>
          </div>
        </div>
      </div>
    </>
  );
};
