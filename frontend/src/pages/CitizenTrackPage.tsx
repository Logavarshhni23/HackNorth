import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { AlertCircle, Bell, CheckCircle2, Clock, Loader2, MapPin, Search, UserCheck } from 'lucide-react';
import { api } from '../api/client';
import type { PetitionCitizenTrack, PetitionStatus } from '../types';
import { DepartmentBadge, StatusBadge, UrgencyBadge } from '../components/StatusBadges';

const TIMELINE_STEPS: PetitionStatus[] = ['Submitted', 'Under Review', 'Assigned', 'In Progress', 'Resolved'];

export const CitizenTrackPage: React.FC = () => {
  const { id } = useParams<{ id?: string }>();
  const navigate = useNavigate();
  const [queryId, setQueryId] = useState(id || '');
  const [petition, setPetition] = useState<PetitionCitizenTrack | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchPetition = async (pid: string) => {
    if (!pid.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.trackPetition(pid.trim());
      setPetition(data);
    } catch (err) {
      setPetition(null);
      setError(err instanceof Error ? err.message : 'Petition not found.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (id) {
      setQueryId(id);
      fetchPetition(id);
    }
  }, [id]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (!queryId.trim()) return;
    navigate(`/track/${encodeURIComponent(queryId.trim().toUpperCase())}`);
  };

  const currentStepIdx = petition ? TIMELINE_STEPS.indexOf(petition.status) : -1;

  return (
    <div className="mx-auto max-w-5xl px-4 py-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Track Citizen Petition</h1>
        <p className="mt-1 text-sm text-slate-600">
          Enter your unique Petition ID (e.g., <code className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-xs">PTN-2026-00001</code>) to check live routing and resolution status.
        </p>
      </div>

      <form onSubmit={handleSearch} className="mb-6 flex flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <Search className="absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={queryId}
            onChange={(e) => setQueryId(e.target.value)}
            placeholder="Enter Petition ID (e.g., PTN-2026-00001)"
            className="w-full rounded-lg border border-slate-300 bg-white py-2.5 pr-4 pl-10 text-sm text-slate-900 focus:border-emerald-700 focus:ring-2 focus:ring-emerald-700/20 focus:outline-none"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-emerald-900 px-5 py-2.5 text-sm font-semibold text-white hover:bg-emerald-800 disabled:opacity-60"
        >
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
          Track Status
        </button>
      </form>

      <div className="mb-6 flex flex-wrap items-center gap-2 text-xs text-slate-500">
        <span>Quick sample IDs:</span>
        {['PTN-2026-00001', 'PTN-2026-00003', 'PTN-2026-00004'].map((sampleId) => (
          <button
            key={sampleId}
            type="button"
            onClick={() => navigate(`/track/${sampleId}`)}
            className="rounded border border-slate-200 bg-white px-2 py-0.5 font-mono text-slate-700 hover:border-emerald-400 hover:text-emerald-800"
          >
            {sampleId}
          </button>
        ))}
      </div>

      {error && (
        <div className="flex items-center gap-2.5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
          <AlertCircle className="h-5 w-5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {!loading && !error && !petition && (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
          Enter a Petition ID above to view its live status timeline, department assignment, and officer updates.
        </div>
      )}

      {petition && (
        <div className="space-y-6">
          {/* Header Summary Card */}
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
            <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-4">
              <div>
                <div className="font-mono text-xs font-semibold text-emerald-700">{petition.petition_id}</div>
                <h2 className="mt-1 text-lg font-bold text-slate-900">{petition.summary}</h2>
                <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-slate-500">
                  <span className="inline-flex items-center gap-1">
                    <MapPin className="h-3.5 w-3.5" />
                    {petition.location}
                  </span>
                  <span className="inline-flex items-center gap-1">
                    <Clock className="h-3.5 w-3.5" />
                    Submitted {new Date(petition.created_at).toLocaleString()}
                  </span>
                </div>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <DepartmentBadge department={petition.assigned_department} />
                <UrgencyBadge urgency={petition.final_urgency} />
                <StatusBadge status={petition.status} />
              </div>
            </div>

            {/* 5-Stage Status Timeline */}
            <div className="mt-6">
              <div className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
                Resolution Progress Timeline
              </div>
              {petition.status === 'Rejected' ? (
                <div className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm font-medium text-rose-800">
                  This petition was marked as Rejected / Closed. See official remarks below.
                </div>
              ) : (
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
                  {TIMELINE_STEPS.map((step, idx) => {
                    const completed = currentStepIdx >= idx;
                    const isCurrent = currentStepIdx === idx;
                    return (
                      <div
                        key={step}
                        className={`rounded-lg border p-3 text-xs transition-colors ${
                          isCurrent
                            ? 'border-emerald-700 bg-emerald-50 font-semibold text-emerald-950'
                            : completed
                            ? 'border-emerald-200 bg-emerald-50/40 text-emerald-800'
                            : 'border-slate-200 bg-slate-50 text-slate-400'
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <span>Step {idx + 1}</span>
                          {completed && <CheckCircle2 className="h-3.5 w-3.5 text-emerald-700" />}
                        </div>
                        <div className="mt-1 text-sm">{step}</div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div className="rounded-lg bg-slate-50 p-3.5 text-xs">
                <div className="font-semibold text-slate-700">Original Submitted Text ({petition.language_name})</div>
                <p className="mt-1 text-slate-600">{petition.original_text}</p>
              </div>
              <div className="rounded-lg bg-slate-50 p-3.5 text-xs">
                <div className="flex items-center gap-1.5 font-semibold text-slate-700">
                  <UserCheck className="h-3.5 w-3.5 text-emerald-700" />
                  Assigned Officer &amp; Priority Reason
                </div>
                <p className="mt-1 font-medium text-slate-900">
                  {petition.assigned_officer || 'Pending Officer Assignment'}
                </p>
                <p className="mt-1 text-slate-600">{petition.urgency_reason}</p>
              </div>
            </div>
          </div>

          {/* Action History & Notifications */}
          <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <h3 className="text-sm font-semibold text-slate-900">Official Action History</h3>
              <div className="mt-4 space-y-3">
                {petition.actions.map((act) => (
                  <div key={act.id} className="border-l-2 border-emerald-700 pl-3 text-xs">
                    <div className="font-semibold text-slate-900">
                      {act.action_type.replace(/_/g, ' ')}
                      {act.new_value ? `: ${act.new_value}` : ''}
                    </div>
                    {act.note && <div className="mt-0.5 text-slate-600">{act.note}</div>}
                    <div className="mt-0.5 text-[11px] text-slate-400">
                      {new Date(act.created_at).toLocaleString()} • {act.actor_role}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <h3 className="flex items-center gap-1.5 text-sm font-semibold text-slate-900">
                <Bell className="h-4 w-4 text-emerald-700" />
                Status Notifications
              </h3>
              <div className="mt-4 space-y-2.5">
                {petition.notifications.length === 0 ? (
                  <p className="text-xs text-slate-500">No notifications recorded yet.</p>
                ) : (
                  petition.notifications.map((n) => (
                    <div key={n.id} className="rounded-lg border border-slate-100 bg-slate-50 p-3 text-xs">
                      <div className="text-slate-800">{n.message}</div>
                      <div className="mt-1 text-[11px] text-slate-400">
                        {new Date(n.created_at).toLocaleString()}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
