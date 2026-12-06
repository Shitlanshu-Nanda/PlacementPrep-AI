import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import { Sidebar } from './components/common/Sidebar';
import { LoadingSpinner } from './components/common/LoadingSpinner';
import { useAuth } from './hooks/useAuth';

import { DashboardPage } from './pages/DashboardPage';
import { DocumentAssistantPage } from './pages/DocumentAssistantPage';
import { ResumeAnalyzerPage } from './pages/ResumeAnalyzerPage';
import { MockInterviewPage } from './pages/MockInterviewPage';
import { CodingPrepPage } from './pages/CodingPrepPage';
import { QuizAssessmentPage } from './pages/QuizAssessmentPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';

import './styles/main.css';

const AppLayout = ({ children }) => (
  <div className="app-shell">
    <Sidebar />
    <main className="main-wrapper">{children}</main>
  </div>
);

/** Redirects to /login if not authenticated; shows spinner while auth is loading. */
const PrivateRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100vh' }}>
        <LoadingSpinner size={36} />
      </div>
    );
  }
  return isAuthenticated ? children : <Navigate to="/login" replace />;
};

/** Redirects authenticated users away from login/register to dashboard. */
const PublicRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100vh' }}>
        <LoadingSpinner size={36} />
      </div>
    );
  }
  return isAuthenticated ? <Navigate to="/" replace /> : children;
};

const AppRoutes = () => (
  <Routes>
    {/* Public auth routes */}
    <Route path="/login" element={<PublicRoute><LoginPage /></PublicRoute>} />
    <Route path="/register" element={<PublicRoute><RegisterPage /></PublicRoute>} />

    {/* Protected application routes */}
    <Route path="/" element={
      <PrivateRoute>
        <AppLayout><DashboardPage /></AppLayout>
      </PrivateRoute>
    } />
    <Route path="/assistant" element={
      <PrivateRoute>
        <AppLayout><DocumentAssistantPage /></AppLayout>
      </PrivateRoute>
    } />
    <Route path="/resume" element={
      <PrivateRoute>
        <AppLayout><ResumeAnalyzerPage /></AppLayout>
      </PrivateRoute>
    } />
    <Route path="/interview" element={
      <PrivateRoute>
        <AppLayout><MockInterviewPage /></AppLayout>
      </PrivateRoute>
    } />
    <Route path="/coding" element={
      <PrivateRoute>
        <AppLayout><CodingPrepPage /></AppLayout>
      </PrivateRoute>
    } />
    <Route path="/quiz" element={
      <PrivateRoute>
        <AppLayout><QuizAssessmentPage /></AppLayout>
      </PrivateRoute>
    } />

    {/* Catch-all */}
    <Route path="*" element={<Navigate to="/" replace />} />
  </Routes>
);

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <AppRoutes />
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  );
}
