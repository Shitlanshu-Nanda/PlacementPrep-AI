import React, { useState } from 'react';
import { Navbar } from '../components/common/Navbar';
import { Code2, Play, Lightbulb, CheckCircle2, ChevronRight } from 'lucide-react';

export const CodingPrepPage = () => {
  const [selectedDifficulty, setSelectedDifficulty] = useState('All');

  const problems = [
    { title: 'Two Sum', difficulty: 'Easy', topic: 'Arrays & Hashing', solved: false },
    { title: 'Longest Substring Without Repeating Characters', difficulty: 'Medium', topic: 'Sliding Window', solved: false },
    { title: 'LRU Cache', difficulty: 'Medium', topic: 'Linked List / Hash Table', solved: false },
    { title: 'Trapping Rain Water', difficulty: 'Hard', topic: 'Two Pointers / Stack', solved: false },
    { title: 'Binary Tree Level Order Traversal', difficulty: 'Medium', topic: 'Trees / BFS', solved: false },
  ];

  return (
    <>
      <Navbar title="Coding Preparation (DSA)" />
      <div className="page-container">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
          <div>
            <h2 style={{ fontSize: '20px', fontWeight: 700 }}>Curated Placement Problems</h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: '14px', marginTop: '4px' }}>
              Master fundamental patterns tested in technical coding rounds with AI hints and complexity analysis.
            </p>
          </div>
        </div>

        <div className="card" style={{ padding: '0', overflow: 'hidden' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-base)', backgroundColor: 'var(--bg-surface-muted)' }}>
                <th style={{ padding: '12px 16px', fontSize: '13px', fontWeight: 600 }}>Status</th>
                <th style={{ padding: '12px 16px', fontSize: '13px', fontWeight: 600 }}>Problem</th>
                <th style={{ padding: '12px 16px', fontSize: '13px', fontWeight: 600 }}>Topic</th>
                <th style={{ padding: '12px 16px', fontSize: '13px', fontWeight: 600 }}>Difficulty</th>
                <th style={{ padding: '12px 16px', fontSize: '13px', fontWeight: 600, textAlign: 'right' }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {problems.map((p, i) => (
                <tr key={i} style={{ borderBottom: '1px solid var(--border-base)', transition: 'background-color 150ms' }}>
                  <td style={{ padding: '14px 16px', width: '60px' }}>
                    <div style={{ width: '18px', height: '18px', borderRadius: '50%', border: '2px solid var(--border-strong)' }} />
                  </td>
                  <td style={{ padding: '14px 16px', fontWeight: 600, fontSize: '14px' }}>{p.title}</td>
                  <td style={{ padding: '14px 16px', color: 'var(--text-secondary)', fontSize: '13px' }}>{p.topic}</td>
                  <td style={{ padding: '14px 16px' }}>
                    <span
                      className={`badge ${
                        p.difficulty === 'Easy'
                          ? 'badge-success'
                          : p.difficulty === 'Medium'
                          ? 'badge-warning'
                          : 'badge-danger'
                      }`}
                    >
                      {p.difficulty}
                    </span>
                  </td>
                  <td style={{ padding: '14px 16px', textAlign: 'right' }}>
                    <button className="btn btn-secondary btn-sm">Solve</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
};
