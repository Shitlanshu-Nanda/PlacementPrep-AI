import React from 'react';
import { Navbar } from '../components/common/Navbar';
import { Video, Cpu, Users, FileCheck2, ArrowRight } from 'lucide-react';

export const MockInterviewPage = () => {
  const tracks = [
    {
      title: 'Technical Interview',
      desc: 'In-depth CS fundamentals, System Design, Data Structures, Algorithms, and Core Tech Stack grilling.',
      icon: Cpu,
    },
    {
      title: 'HR & Behavioral',
      desc: 'STAR method behavioral evaluation, situational assessments, culture fit, and leadership scenarios.',
      icon: Users,
    },
    {
      title: 'Resume-Based Grill',
      desc: 'Dynamic questioning targeted directly at projects, internships, and skill claims listed on your uploaded resume.',
      icon: FileCheck2,
    },
  ];

  return (
    <>
      <Navbar title="AI Mock Interview" />
      <div className="page-container">
        <div style={{ marginBottom: '24px' }}>
          <h2 style={{ fontSize: '20px', fontWeight: 700 }}>Choose Interview Mode</h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: '14px', marginTop: '4px' }}>
            Experience one-question-at-a-time simulated placement interviews with real-time AI scoring and post-session performance reports.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 'var(--space-5)' }}>
          {tracks.map((track, i) => {
            const Icon = track.icon;
            return (
              <div key={i} className="card" style={{ display: 'flex', flexDirection: 'column' }}>
                <div
                  style={{
                    width: '44px',
                    height: '44px',
                    borderRadius: 'var(--radius-md)',
                    backgroundColor: 'var(--brand-primary-light)',
                    color: 'var(--brand-primary)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    marginBottom: '16px',
                  }}
                >
                  <Icon size={22} />
                </div>
                <h3 className="card-title" style={{ fontSize: '17px', marginBottom: '8px' }}>
                  {track.title}
                </h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: '13px', lineHeight: '1.6', flex: 1, marginBottom: '20px' }}>
                  {track.desc}
                </p>
                <button className="btn btn-primary btn-sm" style={{ alignSelf: 'flex-start' }}>
                  Start Session <ArrowRight size={14} />
                </button>
              </div>
            );
          })}
        </div>
      </div>
    </>
  );
};
