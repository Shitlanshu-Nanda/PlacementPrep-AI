import React, { useState, useEffect } from 'react';
import { Navbar } from '../components/common/Navbar';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import {
  FileText,
  FileCheck2,
  Video,
  Code2,
  HelpCircle,
  Sparkles,
  ArrowRight,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { usersAPI } from '../services/api';

export const DashboardPage = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [loadingStats, setLoadingStats] = useState(true);

  useEffect(() => {
    usersAPI
      .getDashboard()
      .then((data) => setDashboardData(data))
      .catch((err) => console.error('Dashboard fetch failed:', err))
      .finally(() => setLoadingStats(false));
  }, []);

  const quickStats = [
    {
      label: 'Documents Indexed',
      value: loadingStats ? '…' : String(dashboardData?.uploaded_documents ?? 0),
      subtext: 'Personal knowledge base',
      icon: FileText,
    },
    {
      label: 'Placement Resources',
      value: loadingStats ? '…' : String(dashboardData?.placement_resources ?? 0),
      subtext: 'Common knowledge library',
      icon: FileCheck2,
    },
    {
      label: 'Chat Sessions',
      value: loadingStats ? '…' : String(dashboardData?.active_chat_sessions ?? 0),
      subtext: 'Active RAG conversations',
      icon: Video,
    },
    {
      label: 'Readiness Score',
      value: loadingStats ? '…' : dashboardData?.readiness_score != null ? `${dashboardData.readiness_score}%` : '--',
      subtext: 'Overall placement readiness',
      icon: Code2,
    },
  ];

  const modules = [
    {
      title: 'AI Document Assistant',
      desc: 'Query your personal study notes and common placement knowledge using dual RAG with verifiable source citations.',
      link: '/assistant',
      icon: FileText,
      badge: 'Dual RAG',
    },
    {
      title: 'AI Resume Analyzer',
      desc: 'ATS scan, role gap analysis, and personalized interview questions based on your resume.',
      link: '/resume',
      icon: FileCheck2,
      badge: 'ATS Scanner',
    },
    {
      title: 'AI Mock Interview',
      desc: 'Interactive Technical, HR, and Resume interviews with real-time feedback and final readiness report.',
      link: '/interview',
      icon: Video,
      badge: 'Adaptive Q&A',
    },
    {
      title: 'Coding Preparation',
      desc: 'Curated placement DSA problems with Monaco code editor, progressive hints, and complexity analysis.',
      link: '/coding',
      icon: Code2,
      badge: 'Curated DSA',
    },
    {
      title: 'AI Quiz & Assessment',
      desc: 'Generate targeted quizzes from uploaded docs or placement topics with weak-area diagnostics.',
      link: '/quiz',
      icon: HelpCircle,
      badge: 'Self-Test',
    },
  ];

  return (
    <>
      <Navbar title="Student Placement Dashboard" />
      <div className="page-container">
        {/* Welcome Banner */}
        <div
          className="card"
          style={{
            marginBottom: 'var(--space-6)',
            background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.08), rgba(139, 92, 246, 0.05))',
            borderColor: 'rgba(99, 102, 241, 0.2)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div>
              <span className="badge badge-success" style={{ marginBottom: '8px' }}>
                <Sparkles size={12} /> System Ready
              </span>
              <h2 style={{ fontSize: '22px', fontWeight: 700, margin: '6px 0' }}>
                Welcome to PlacementPrep AI
              </h2>
              <p style={{ color: 'var(--text-secondary)', fontSize: '14px', maxWidth: '640px' }}>
                Your unified placement readiness platform powered by Dual-Knowledge RAG. Upload your personal notes,
                study common placement resources, practice DSA, and run mock interviews.
              </p>
            </div>
            <Link to="/assistant" className="btn btn-primary">
              Open Document Assistant <ArrowRight size={16} />
            </Link>
          </div>
        </div>

        {/* Stats Grid */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
            gap: 'var(--space-4)',
            marginBottom: 'var(--space-6)',
          }}
        >
          {quickStats.map((stat, i) => {
            const Icon = stat.icon;
            return (
              <div key={i} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <span style={{ fontSize: '13px', color: 'var(--text-secondary)', fontWeight: 600 }}>
                    {stat.label}
                  </span>
                  <Icon size={18} style={{ color: 'var(--brand-primary)' }} />
                </div>
                <div style={{ fontSize: '28px', fontWeight: 800, color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  {loadingStats ? <LoadingSpinner size={22} /> : stat.value}
                </div>
                <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{stat.subtext}</span>
              </div>
            );
          })}
        </div>

        {/* Modules Grid */}
        <h3 style={{ fontSize: '18px', fontWeight: 700, marginBottom: 'var(--space-4)' }}>
          Placement Preparation Modules
        </h3>
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
            gap: 'var(--space-4)',
          }}
        >
          {modules.map((mod, i) => {
            const Icon = mod.icon;
            return (
              <div key={i} className="card" style={{ display: 'flex', flexDirection: 'column' }}>
                <div className="card-header">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <div
                      style={{
                        padding: '8px',
                        borderRadius: 'var(--radius-md)',
                        backgroundColor: 'var(--brand-primary-light)',
                        color: 'var(--brand-primary)',
                      }}
                    >
                      <Icon size={20} />
                    </div>
                    <div>
                      <h4 className="card-title">{mod.title}</h4>
                      <span className="badge" style={{ marginTop: '2px' }}>
                        {mod.badge}
                      </span>
                    </div>
                  </div>
                </div>
                <p
                  style={{
                    fontSize: '13px',
                    color: 'var(--text-secondary)',
                    lineHeight: '1.6',
                    flex: 1,
                    marginBottom: '16px',
                  }}
                >
                  {mod.desc}
                </p>
                <Link to={mod.link} className="btn btn-secondary btn-sm" style={{ alignSelf: 'flex-start' }}>
                  Launch Module <ArrowRight size={14} />
                </Link>
              </div>
            );
          })}
        </div>
      </div>
    </>
  );
};
