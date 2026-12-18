import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { Navbar } from './components/Navbar';
import { CitizenSubmitPage } from './pages/CitizenSubmitPage';
import { CitizenTrackPage } from './pages/CitizenTrackPage';
import { ClerkLoginPage } from './pages/ClerkLoginPage';
import { ClerkDashboardPage } from './pages/ClerkDashboardPage';
import { ClerkDetailPage } from './pages/ClerkDetailPage';
import { ClerkAnalyticsPage } from './pages/ClerkAnalyticsPage';

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-slate-50 text-slate-900">
        <Navbar />
        <main>
          <Routes>
            <Route path="/" element={<CitizenSubmitPage />} />
            <Route path="/submit" element={<CitizenSubmitPage />} />
            <Route path="/track" element={<CitizenTrackPage />} />
            <Route path="/track/:id" element={<CitizenTrackPage />} />
            <Route path="/clerk/login" element={<ClerkLoginPage />} />
            <Route path="/clerk" element={<ClerkDashboardPage />} />
            <Route path="/clerk/petitions/:id" element={<ClerkDetailPage />} />
            <Route path="/clerk/analytics" element={<ClerkAnalyticsPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
};

export default App;
