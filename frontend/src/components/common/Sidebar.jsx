import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  FileText,
  FileCheck2,
  Video,
  Code2,
  HelpCircle,
  LogOut,
  Sparkles,
} from 'lucide-react';
import { useAuth } from '../../hooks/useAuth';

export const Sidebar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navItems = [
    { to: '/', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/assistant', label: 'Document Assistant', icon: FileText },
    { to: '/resume', label: 'Resume Analyzer', icon: FileCheck2 },
    { to: '/interview', label: 'Mock Interview', icon: Video },
    { to: '/coding', label: 'Coding Preparation', icon: Code2 },
    { to: '/quiz', label: 'Quiz & Assessment', icon: HelpCircle },
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="sidebar-brand-icon">
          <Sparkles size={20} />
        </div>
        <div>
          <span className="sidebar-brand-text">PlacementPrep</span>
        </div>
        <span className="sidebar-brand-badge">RAG</span>
      </div>

      <nav className="sidebar-nav">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
              end={item.to === '/'}
            >
              <Icon className="nav-icon" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <div style={{ display: 'flex', flexDirection: 'column' }}>
          <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-primary)' }}>
            {user?.full_name || 'Student'}
          </span>
          <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
            {user?.target_role || 'Candidate'}
          </span>
        </div>
        <button
          className="btn-icon"
          onClick={handleLogout}
          title="Sign out"
          aria-label="Sign out"
        >
          <LogOut size={16} />
        </button>
      </div>
    </aside>
  );
};
