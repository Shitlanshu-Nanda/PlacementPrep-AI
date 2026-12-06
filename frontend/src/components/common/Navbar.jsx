import React from 'react';
import { ThemeToggle } from './ThemeToggle';
import { Sparkles, User } from 'lucide-react';
import { useAuth } from '../../hooks/useAuth';

export const Navbar = ({ title }) => {
  const { user } = useAuth();

  return (
    <header className="navbar">
      <div className="navbar-left">
        <h1 className="navbar-title">{title}</h1>
      </div>
      <div className="navbar-right">
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '4px 10px',
            backgroundColor: 'var(--bg-surface-muted)',
            borderRadius: 'var(--radius-full)',
            border: '1px solid var(--border-base)',
          }}
        >
          <Sparkles size={14} style={{ color: 'var(--brand-primary)' }} />
          <span style={{ fontSize: '12px', fontWeight: 600 }}>Dual RAG Active</span>
        </div>
        <ThemeToggle />
      </div>
    </header>
  );
};
