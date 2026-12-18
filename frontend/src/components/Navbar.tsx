import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { BarChart3, ClipboardList, FilePlus2, Landmark, LogOut, Search, ShieldCheck } from 'lucide-react';
import { clearAuth, getStoredUser } from '../api/client';

export const Navbar: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const user = getStoredUser();
  const isClerk = user && (user.role === 'clerk' || user.role === 'admin');

  const handleLogout = () => {
    clearAuth();
    navigate('/clerk/login');
  };

  const navLinkClass = (active: boolean) =>
    `inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
      active
        ? 'bg-emerald-900/90 text-white shadow-xs'
        : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
    }`;

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur-sm">
      <div className="bg-emerald-950 px-4 py-1.5 text-xs text-emerald-100">
        <div className="mx-auto flex max-w-7xl items-center justify-between">
          <span className="font-medium tracking-wide">
            MUNICIPAL GRIEVANCE &amp; PETITION TRIAGE PORTAL • AI-ASSISTED CIVIC ROUTING
          </span>
          <span className="hidden sm:inline text-emerald-300">
            English • தமிழ் • हिन्दी • తెలుగు
          </span>
        </div>
      </div>

      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-900 text-white shadow-xs">
            <Landmark className="h-5 w-5" />
          </div>
          <div>
            <div className="text-base font-bold tracking-tight text-slate-900">CivicTriage</div>
            <div className="text-[11px] font-medium text-slate-500">Petition Triage Engine</div>
          </div>
        </Link>

        <nav className="flex flex-wrap items-center gap-1.5">
          <Link to="/" className={navLinkClass(location.pathname === '/' || location.pathname === '/submit')}>
            <FilePlus2 className="h-4 w-4" />
            <span>Submit Grievance</span>
          </Link>
          <Link to="/track" className={navLinkClass(location.pathname.startsWith('/track'))}>
            <Search className="h-4 w-4" />
            <span>Track Petition</span>
          </Link>

          <div className="mx-1.5 hidden h-5 w-px bg-slate-200 sm:block" />

          {isClerk ? (
            <>
              <Link
                to="/clerk"
                className={navLinkClass(
                  location.pathname === '/clerk' || location.pathname.startsWith('/clerk/petitions')
                )}
              >
                <ClipboardList className="h-4 w-4" />
                <span>Triage Queue</span>
              </Link>
              <Link
                to="/clerk/analytics"
                className={navLinkClass(location.pathname === '/clerk/analytics')}
              >
                <BarChart3 className="h-4 w-4" />
                <span>Analytics &amp; Hotspots</span>
              </Link>
              <div className="ml-2 flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs">
                <ShieldCheck className="h-4 w-4 text-emerald-700" />
                <span className="hidden md:inline font-medium text-slate-700">{user.full_name}</span>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="ml-1 inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-slate-600 hover:bg-slate-200 hover:text-slate-900"
                  title="Sign out"
                >
                  <LogOut className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">Sign Out</span>
                </button>
              </div>
            </>
          ) : (
            <Link
              to="/clerk/login"
              className={navLinkClass(location.pathname === '/clerk/login')}
            >
              <ShieldCheck className="h-4 w-4" />
              <span>Clerk Console</span>
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
};
