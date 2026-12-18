import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertCircle, Loader2, Lock, Mail, ShieldCheck } from 'lucide-react';
import { api, saveAuth } from '../api/client';

export const ClerkLoginPage: React.FC = () => {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const res = await api.login(email.trim(), password);
      if (res.user.role !== 'clerk' && res.user.role !== 'admin') {
        setError('This console is restricted to authorized Clerks and Administrators.');
        setLoading(false);
        return;
      }
      saveAuth(res.access_token, res.user);
      navigate('/clerk');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (demoEmail: string, demoPwd: string) => {
    setEmail(demoEmail);
    setPassword(demoPwd);
    setError(null);
  };

  return (
    <div className="mx-auto flex min-h-[calc(100vh-140px)] max-w-md items-center px-4 py-12">
      <div className="w-full rounded-xl border border-slate-200 bg-white p-7 shadow-sm">
        <div className="flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-900 text-white">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-slate-900">Clerk &amp; Admin Console</h1>
            <p className="text-xs text-slate-500">Sign in to review, route, and resolve citizen petitions</p>
          </div>
        </div>

        {error && (
          <div className="mt-4 flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <div>
            <label htmlFor="clerk-email" className="mb-1 block text-xs font-medium text-slate-700">
              Official Email
            </label>
            <div className="relative">
              <Mail className="absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                id="clerk-email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="clerk@civic.gov.in"
                className="w-full rounded-lg border border-slate-300 py-2 pr-3 pl-9 text-sm focus:border-emerald-700 focus:ring-2 focus:ring-emerald-700/20 focus:outline-none"
                required
              />
            </div>
          </div>

          <div>
            <label htmlFor="clerk-password" className="mb-1 block text-xs font-medium text-slate-700">
              Password
            </label>
            <div className="relative">
              <Lock className="absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                id="clerk-password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full rounded-lg border border-slate-300 py-2 pr-3 pl-9 text-sm focus:border-emerald-700 focus:ring-2 focus:ring-emerald-700/20 focus:outline-none"
                required
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-emerald-900 py-2.5 text-sm font-semibold text-white hover:bg-emerald-800 disabled:opacity-60"
          >
            {loading && <Loader2 className="h-4 w-4 animate-spin" />}
            Sign In to Console
          </button>
        </form>

        <div className="mt-6 rounded-lg border border-slate-200 bg-slate-50 p-3.5 text-xs">
          <div className="font-semibold text-slate-700">Demo Officer Accounts</div>
          <div className="mt-2 flex flex-col gap-2">
            <button
              type="button"
              onClick={() => fillDemo('clerk@civic.gov.in', 'Clerk@2026')}
              className="flex items-center justify-between rounded border border-slate-200 bg-white px-2.5 py-1.5 text-left hover:border-emerald-400"
            >
              <div>
                <div className="font-medium text-slate-900">Senior Triage Clerk</div>
                <div className="text-[11px] text-slate-500">clerk@civic.gov.in / Clerk@2026</div>
              </div>
              <span className="text-[11px] font-semibold text-emerald-700">Use</span>
            </button>
            <button
              type="button"
              onClick={() => fillDemo('admin@civic.gov.in', 'Admin@2026')}
              className="flex items-center justify-between rounded border border-slate-200 bg-white px-2.5 py-1.5 text-left hover:border-emerald-400"
            >
              <div>
                <div className="font-medium text-slate-900">Municipal Commissioner</div>
                <div className="text-[11px] text-slate-500">admin@civic.gov.in / Admin@2026</div>
              </div>
              <span className="text-[11px] font-semibold text-emerald-700">Use</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
