import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AlertCircle, ArrowLeft, Loader2, MapPin } from 'lucide-react';
import { api, getStoredUser } from '../api/client';
import type { AnalyticsOverview } from '../types';

export const ClerkAnalyticsPage: React.FC = () => {
  const navigate = useNavigate();
  const user = getStoredUser();
  const [data, setData] = useState<AnalyticsOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== 'clerk' && user.role !== 'admin')) {
      navigate('/clerk/login');
      return;
    }
    api
      .getAnalytics()
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load analytics'))
      .finally(() => setLoading(false));
  }, [user, navigate]);

  if (loading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-16 text-center text-sm text-slate-500">
        <Loader2 className="mx-auto mb-2 h-6 w-6 animate-spin text-emerald-700" />
        Loading analytics &amp; hotspot data...
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-8">
        <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
          <AlertCircle className="h-4 w-4" />
          <span>{error || 'No analytics data available.'}</span>
        </div>
      </div>
    );
  }

  const maxDept = Math.max(1, ...data.department_distribution.map((d) => d.count));
  const maxUrg = Math.max(1, ...data.urgency_distribution.map((u) => u.count));
  const maxTrend = Math.max(1, ...data.trends.map((t) => t.count));

  // Normalize lat/lng onto a clean 0..100 SVG coordinate grid for ward hotspot visualization
  const lats = data.hotspots.map((h) => h.lat);
  const lngs = data.hotspots.map((h) => h.lng);
  const minLat = lats.length ? Math.min(...lats) - 0.02 : 12.88;
  const maxLat = lats.length ? Math.max(...lats) + 0.02 : 13.15;
  const minLng = lngs.length ? Math.min(...lngs) - 0.02 : 80.08;
  const maxLng = lngs.length ? Math.max(...lngs) + 0.02 : 80.30;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <Link to="/clerk" className="inline-flex items-center gap-1.5 text-xs font-medium text-emerald-800">
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to Triage Queue
          </Link>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-900">
            Civic Analytics &amp; Complaint Hotspots
          </h1>
          <p className="text-sm text-slate-600">
            Real-time department distribution, urgency breakdown, volume trends, and ward-level spatial clusters.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Department Distribution */}
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900">Petitions by Department</h2>
          <div className="mt-4 space-y-3">
            {data.department_distribution.map((d) => (
              <div key={d.name} className="flex items-center gap-3 text-xs">
                <div className="w-24 font-medium text-slate-700">{d.name}</div>
                <div className="h-3 flex-1 overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="h-full rounded-full bg-emerald-800"
                    style={{ width: `${(d.count / maxDept) * 100}%` }}
                  />
                </div>
                <div className="w-8 text-right font-mono font-semibold text-slate-800">{d.count}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Urgency Distribution */}
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900">Urgency Breakdown</h2>
          <div className="mt-4 space-y-3">
            {data.urgency_distribution.map((u) => {
              const barColor =
                u.name === 'Critical'
                  ? 'bg-red-600'
                  : u.name === 'High'
                  ? 'bg-amber-500'
                  : u.name === 'Medium'
                  ? 'bg-sky-600'
                  : 'bg-slate-400';
              return (
                <div key={u.name} className="flex items-center gap-3 text-xs">
                  <div className="w-24 font-medium text-slate-700">{u.name}</div>
                  <div className="h-3 flex-1 overflow-hidden rounded-full bg-slate-100">
                    <div className={`h-full rounded-full ${barColor}`} style={{ width: `${(u.count / maxUrg) * 100}%` }} />
                  </div>
                  <div className="w-8 text-right font-mono font-semibold text-slate-800">{u.count}</div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Daily Volume Trend */}
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
          <h2 className="text-sm font-semibold text-slate-900">Daily Petition Intake Trend</h2>
          {data.trends.length === 0 ? (
            <p className="mt-4 text-xs text-slate-500">Not enough dated records yet.</p>
          ) : (
            <div className="mt-5 flex h-44 items-end gap-2 border-b border-slate-200 pb-2">
              {data.trends.map((t) => (
                <div key={t.date} className="flex flex-1 flex-col items-center gap-1">
                  <span className="font-mono text-[10px] font-semibold text-slate-700">{t.count}</span>
                  <div
                    className="w-full max-w-[32px] rounded-t bg-emerald-700 transition-all"
                    style={{ height: `${Math.max(8, (t.count / maxTrend) * 120)}px` }}
                    title={`${t.date}: ${t.count} petitions`}
                  />
                  <span className="text-[10px] text-slate-500">{t.date.slice(5)}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Geographic Hotspot Map */}
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-1.5 text-sm font-semibold text-slate-900">
              <MapPin className="h-4 w-4 text-emerald-700" />
              Ward Complaint Hotspot Map
            </h2>
            <span className="text-[11px] text-slate-500">{data.hotspots.length} geocoded wards</span>
          </div>

          {data.hotspots.length === 0 ? (
            <p className="mt-4 text-xs text-slate-500">
              No geocoded location coordinates available yet.
            </p>
          ) : (
            <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div className="relative h-56 overflow-hidden rounded-lg border border-slate-200 bg-slate-900 p-2">
                <svg viewBox="0 0 100 100" className="h-full w-full">
                  <defs>
                    <pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse">
                      <path d="M 10 0 L 0 0 0 10" fill="none" stroke="#1e293b" strokeWidth="0.4" />
                    </pattern>
                  </defs>
                  <rect width="100" height="100" fill="url(#grid)" />
                  {data.hotspots.map((h) => {
                    const x = 10 + ((h.lng - minLng) / Math.max(0.01, maxLng - minLng)) * 80;
                    const y = 90 - ((h.lat - minLat) / Math.max(0.01, maxLat - minLat)) * 80;
                    const r = Math.min(9, 2.5 + h.count * 1.1);
                    const hasCrit = h.critical_count > 0;
                    return (
                      <g key={h.area}>
                        <circle
                          cx={x}
                          cy={y}
                          r={r}
                          fill={hasCrit ? 'rgba(239, 68, 68, 0.75)' : 'rgba(16, 185, 129, 0.75)'}
                          stroke="#ffffff"
                          strokeWidth="0.6"
                        />
                        <text x={x + r + 1.2} y={y + 1.2} fontSize="3.2" fill="#e2e8f0">
                          {h.area} ({h.count})
                        </text>
                      </g>
                    );
                  })}
                </svg>
              </div>

              <div className="max-h-56 space-y-2 overflow-y-auto pr-1 text-xs">
                {data.hotspots.map((h) => (
                  <div key={h.area} className="rounded-lg border border-slate-200 bg-slate-50 p-2.5">
                    <div className="flex items-center justify-between font-semibold text-slate-900">
                      <span>{h.area}</span>
                      <span className="font-mono text-emerald-800">{h.count} petitions</span>
                    </div>
                    <div className="mt-0.5 text-[11px] text-slate-500">
                      Top: {h.top_department}
                      {h.critical_count > 0 && (
                        <span className="ml-2 font-semibold text-red-700">• {h.critical_count} Critical</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
