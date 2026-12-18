import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  AlertCircle,
  AlertOctagon,
  ArrowLeft,
  CheckCircle2,
  CopyCheck,
  History,
  Loader2,
  MapPin,
  Save,
  Sparkles,
} from 'lucide-react';
import { api, getStoredUser } from '../api/client';
import type { Department, PetitionDetail, PetitionStatus, Urgency } from '../types';
import { DepartmentBadge, HumanReviewBadge, StatusBadge, UrgencyBadge } from '../components/StatusBadges';

const DEPARTMENTS: Department[] = ['Water', 'Roads', 'Electricity', 'Sanitation', 'Health', 'Police'];
const URGENCIES: Urgency[] = ['Critical', 'High', 'Medium', 'Low'];
const STATUSES: PetitionStatus[] = ['Submitted', 'Under Review', 'Assigned', 'In Progress', 'Resolved', 'Rejected'];

export const ClerkDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const user = getStoredUser();

  const [detail, setDetail] = useState<PetitionDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [saveMessage, setSaveMessage] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const [assignedDept, setAssignedDept] = useState<Department>('Water');
  const [finalUrgency, setFinalUrgency] = useState<Urgency>('Medium');
  const [assignedOfficer, setAssignedOfficer] = useState('');
  const [triageNote, setTriageNote] = useState('');

  const [newStatus, setNewStatus] = useState<PetitionStatus>('Under Review');
  const [statusNote, setStatusNote] = useState('');

  useEffect(() => {
    if (!user || (user.role !== 'clerk' && user.role !== 'admin')) {
      navigate('/clerk/login');
    }
  }, [user, navigate]);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    setError(null);
    api
      .getPetitionDetail(id)
      .then((data) => {
        setDetail(data);
        setAssignedDept(data.assigned_department);
        setFinalUrgency(data.final_urgency);
        setAssignedOfficer(data.assigned_officer || '');
        setNewStatus(data.status);
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load petition'))
      .finally(() => setLoading(false));
  }, [id]);

  const handleSaveTriage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!detail) return;
    setSaving(true);
    setSaveMessage(null);
    setError(null);
    try {
      const updated = await api.updateTriage(detail.petition_id, {
        assigned_department: assignedDept,
        final_urgency: finalUrgency,
        assigned_officer: assignedOfficer.trim() || undefined,
        mark_reviewed: true,
        note: triageNote.trim() || undefined,
      });
      setDetail(updated);
      setNewStatus(updated.status);
      setTriageNote('');
      setSaveMessage('Triage assignment & officer routing saved.');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save triage');
    } finally {
      setSaving(false);
    }
  };

  const handleUpdateStatus = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!detail) return;
    setSaving(true);
    setSaveMessage(null);
    setError(null);
    try {
      const updated = await api.updateStatus(detail.petition_id, newStatus, statusNote.trim() || undefined);
      setDetail(updated);
      setStatusNote('');
      setSaveMessage(`Status updated to "${updated.status}" and citizen notified.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update status');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="mx-auto max-w-6xl px-4 py-16 text-center text-sm text-slate-500">
        <Loader2 className="mx-auto mb-2 h-6 w-6 animate-spin text-emerald-700" />
        Loading petition details...
      </div>
    );
  }

  if (!detail) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-12">
        <div className="rounded-xl border border-red-200 bg-red-50 p-5 text-sm text-red-800">
          {error || 'Petition not found.'}
        </div>
        <Link to="/clerk" className="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-emerald-800">
          <ArrowLeft className="h-4 w-4" />
          Back to Triage Queue
        </Link>
      </div>
    );
  }

  const sortedProbs = Object.entries(detail.department_probabilities || {}).sort((a, b) => b[1] - a[1]);

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <Link
          to="/clerk"
          className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Triage Queue
        </Link>
        <div className="flex flex-wrap items-center gap-2">
          <DepartmentBadge department={detail.assigned_department} />
          <UrgencyBadge urgency={detail.final_urgency} />
          <StatusBadge status={detail.status} />
          {detail.needs_human_review && <HumanReviewBadge />}
        </div>
      </div>

      {saveMessage && (
        <div className="mb-5 flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 p-3.5 text-sm text-emerald-900">
          <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-700" />
          <span>{saveMessage}</span>
        </div>
      )}
      {error && (
        <div className="mb-5 flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 p-3.5 text-sm text-red-800">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Left: AI Inspection & Duplicate Matches */}
        <div className="space-y-6 lg:col-span-7">
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <span className="font-mono text-xs font-bold text-emerald-800">{detail.petition_id}</span>
                <h1 className="mt-0.5 text-lg font-bold text-slate-900">{detail.summary}</h1>
              </div>
              <span className="rounded bg-slate-100 px-2 py-1 text-[11px] font-semibold text-slate-700">
                {detail.language_name} ({Math.round(detail.language_confidence * 100)}%)
              </span>
            </div>

            <div className="mt-4 flex flex-wrap items-center gap-4 text-xs text-slate-500">
              <span className="inline-flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5" />
                {detail.location}
              </span>
              <span>Citizen: {detail.citizen_name || 'Anonymous'}</span>
              <span>Model: {detail.model_mode.toUpperCase()}</span>
            </div>

            <div className="mt-4 rounded-lg border border-slate-200 bg-slate-50 p-4">
              <div className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Original Complaint Text (Verbatim)
              </div>
              <p className="mt-1.5 text-sm leading-relaxed text-slate-900">{detail.original_text}</p>
            </div>

            {detail.needs_human_review && detail.review_reasons.length > 0 && (
              <div className="mt-4 rounded-lg border border-orange-200 bg-orange-50 p-3.5 text-xs text-orange-900">
                <div className="flex items-center gap-1.5 font-semibold">
                  <AlertOctagon className="h-4 w-4 text-orange-700" />
                  Human Review Required
                </div>
                <ul className="mt-1 list-disc pl-5">
                  {detail.review_reasons.map((r, i) => (
                    <li key={i}>{r}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          {/* AI Triage Explainability */}
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
              <Sparkles className="h-4 w-4 text-emerald-700" />
              AI Classification &amp; Urgency Explanation
            </div>

            <div className="mt-4 rounded-lg bg-slate-50 p-3.5 text-xs">
              <div className="font-semibold text-slate-700">
                Urgency Prediction: {detail.predicted_urgency} ({Math.round(detail.urgency_confidence * 100)}%)
              </div>
              <p className="mt-1 text-slate-600">{detail.urgency_reason}</p>
            </div>

            <div className="mt-4">
              <div className="mb-2 text-xs font-semibold text-slate-700">
                Department Probability Breakdown (Predicted: {detail.predicted_department})
              </div>
              <div className="space-y-2">
                {sortedProbs.map(([dept, prob]) => (
                  <div key={dept} className="flex items-center gap-3 text-xs">
                    <div className="w-24 font-medium text-slate-700">{dept}</div>
                    <div className="h-2 flex-1 overflow-hidden rounded-full bg-slate-100">
                      <div
                        className={`h-full rounded-full ${
                          dept === detail.predicted_department ? 'bg-emerald-700' : 'bg-slate-400'
                        }`}
                        style={{ width: `${Math.round(prob * 100)}%` }}
                      />
                    </div>
                    <div className="w-10 text-right font-mono text-slate-600">{Math.round(prob * 100)}%</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Semantic Duplicate Matches */}
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
              <CopyCheck className="h-4 w-4 text-amber-600" />
              Semantic Duplicate Matches ({detail.duplicates.length})
            </div>
            {detail.duplicates.length === 0 ? (
              <p className="mt-3 text-xs text-slate-500">
                No similar existing petitions exceeded the semantic similarity threshold.
              </p>
            ) : (
              <div className="mt-3 space-y-2.5">
                {detail.duplicates.map((d) => (
                  <div key={d.petition_id} className="rounded-lg border border-amber-200 bg-amber-50/50 p-3 text-xs">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <Link
                        to={`/clerk/petitions/${d.petition_id}`}
                        className="font-mono font-semibold text-emerald-800 hover:underline"
                      >
                        {d.petition_id}
                      </Link>
                      <div className="flex items-center gap-2">
                        {d.same_location && (
                          <span className="rounded bg-emerald-100 px-1.5 py-0.5 text-[10px] font-semibold text-emerald-800">
                            Same Ward
                          </span>
                        )}
                        <span className="rounded bg-amber-100 px-2 py-0.5 font-semibold text-amber-900">
                          {Math.round(d.adjusted_score * 100)}% match (cos: {d.raw_similarity.toFixed(2)})
                        </span>
                      </div>
                    </div>
                    <p className="mt-1 text-slate-800">{d.summary}</p>
                    <div className="mt-1 text-[11px] text-slate-500">
                      {d.location} • {d.department} • Status: {d.status}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right: Clerk Actions & Audit Log */}
        <div className="space-y-6 lg:col-span-5">
          <form onSubmit={handleSaveTriage} className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
            <h2 className="text-sm font-semibold text-slate-900">Human Correction &amp; Department Routing</h2>
            <div className="mt-4 space-y-4 text-sm">
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">Assigned Department</label>
                <select
                  value={assignedDept}
                  onChange={(e) => setAssignedDept(e.target.value as Department)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  {DEPARTMENTS.map((d) => (
                    <option key={d} value={d}>
                      {d}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">Final Urgency Level</label>
                <select
                  value={finalUrgency}
                  onChange={(e) => setFinalUrgency(e.target.value as Urgency)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  {URGENCIES.map((u) => (
                    <option key={u} value={u}>
                      {u}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">Assign Field Officer</label>
                <input
                  type="text"
                  value={assignedOfficer}
                  onChange={(e) => setAssignedOfficer(e.target.value)}
                  placeholder="e.g., Er. S. Raghavan"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>

              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">Routing Note (Optional)</label>
                <textarea
                  rows={2}
                  value={triageNote}
                  onChange={(e) => setTriageNote(e.target.value)}
                  placeholder="Reason for override or dispatch instructions..."
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>

              <button
                type="submit"
                disabled={saving}
                className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-emerald-900 py-2.5 text-sm font-semibold text-white hover:bg-emerald-800 disabled:opacity-60"
              >
                <Save className="h-4 w-4" />
                Confirm &amp; Save Triage
              </button>
            </div>
          </form>

          <form onSubmit={handleUpdateStatus} className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
            <h2 className="text-sm font-semibold text-slate-900">Update Resolution Status</h2>
            <div className="mt-4 space-y-4 text-sm">
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">Petition Status</label>
                <select
                  value={newStatus}
                  onChange={(e) => setNewStatus(e.target.value as PetitionStatus)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  {STATUSES.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-slate-700">Citizen-Visible Remark</label>
                <textarea
                  rows={2}
                  value={statusNote}
                  onChange={(e) => setStatusNote(e.target.value)}
                  placeholder="e.g., Field crew dispatched to inspect pipeline..."
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <button
                type="submit"
                disabled={saving}
                className="inline-flex w-full items-center justify-center gap-2 rounded-lg border border-emerald-900 bg-white py-2.5 text-sm font-semibold text-emerald-900 hover:bg-emerald-50 disabled:opacity-60"
              >
                Update Status &amp; Notify Citizen
              </button>
            </div>
          </form>

          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
            <h2 className="flex items-center gap-1.5 text-sm font-semibold text-slate-900">
              <History className="h-4 w-4 text-slate-500" />
              Audit Trail &amp; Action History
            </h2>
            <div className="mt-4 space-y-3">
              {detail.actions.map((act) => (
                <div key={act.id} className="border-l-2 border-slate-300 pl-3 text-xs">
                  <div className="font-semibold text-slate-900">
                    {act.action_type.replace(/_/g, ' ')}
                    {act.old_value && act.new_value ? ` (${act.old_value} -> ${act.new_value})` : ''}
                  </div>
                  {act.note && <div className="mt-0.5 text-slate-600">{act.note}</div>}
                  <div className="mt-0.5 text-[11px] text-slate-400">
                    {act.actor_email} • {new Date(act.created_at).toLocaleString()}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
