import React, { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  AlertOctagon,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  CopyCheck,
  ExternalLink,
  FileStack,
  Flame,
  Loader2,
  Search,
} from 'lucide-react';
import { api, getStoredUser } from '../api/client';
import type { AnalyticsOverview, PetitionListResponse } from '../types';
import { DepartmentBadge, HumanReviewBadge, StatusBadge, UrgencyBadge } from '../components/StatusBadges';

const DEPARTMENTS = ['All', 'Water', 'Roads', 'Electricity', 'Sanitation', 'Health', 'Police'];
const URGENCIES = ['All', 'Critical', 'High', 'Medium', 'Low'];
const STATUSES = ['All', 'Submitted', 'Under Review', 'Assigned', 'In Progress', 'Resolved', 'Rejected'];

export const ClerkDashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const user = getStoredUser();

  const [analytics, setAnalytics] = useState<AnalyticsOverview | null>(null);
  const [listData, setListData] = useState<PetitionListResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [department, setDepartment] = useState('All');
  const [urgency, setUrgency] = useState('All');
  const [statusFilter, setStatusFilter] = useState('All');
  const [needsReview, setNeedsReview] = useState(false);
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);

  useEffect(() => {
    if (!user || (user.role !== 'clerk' && user.role !== 'admin')) {
      navigate('/clerk/login');
    }
  }, [user, navigate]);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [an, list] = await Promise.all([
        api.getAnalytics(),
        api.listPetitions({
          department,
          urgency,
          status: statusFilter,
          needs_review: needsReview ? true : null,
          search: search.trim(),
          page,
          page_size: 10,
        }),
      ]);
      setAnalytics(an);
      setListData(list);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  }, [department, urgency, statusFilter, needsReview, search, page]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const kpis = analytics?.kpis;

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">Clerk Triage Queue</h1>
          <p className="mt-1 text-sm text-slate-600">
            Review AI-classified grievances, inspect duplicate clusters, override routing, and update status.
          </p>
        </div>
        <Link
          to="/clerk/analytics"
          className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >
          View Analytics &amp; Hotspot Map
        </Link>
      </div>

      {/* KPI Strip */}
      <div className="mb-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs font-medium text-slate-500">
            <span>Total Petitions</span>
            <FileStack className="h-4 w-4 text-slate-400" />
          </div>
          <div className="mt-2 text-2xl font-bold text-slate-900">{kpis?.total ?? '—'}</div>
          <div className="mt-1 text-[11px] text-slate-500">
            AI agreement rate: {kpis ? `${kpis.ai_agreement_rate}%` : '—'}
          </div>
        </div>

        <div className="rounded-xl border border-orange-200 bg-orange-50/40 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs font-medium text-orange-800">
            <span>Pending Human Review</span>
            <AlertOctagon className="h-4 w-4 text-orange-600" />
          </div>
          <div className="mt-2 text-2xl font-bold text-orange-950">{kpis?.pending_review ?? '—'}</div>
          <div className="mt-1 text-[11px] text-orange-700">Low-confidence or critical cases</div>
        </div>

        <div className="rounded-xl border border-red-200 bg-red-50/40 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs font-medium text-red-800">
            <span>Active Critical</span>
            <Flame className="h-4 w-4 text-red-600" />
          </div>
          <div className="mt-2 text-2xl font-bold text-red-950">{kpis?.critical_active ?? '—'}</div>
          <div className="mt-1 text-[11px] text-red-700">Unresolved emergencies</div>
        </div>

        <div className="rounded-xl border border-emerald-200 bg-emerald-50/40 p-4 shadow-xs">
          <div className="flex items-center justify-between text-xs font-medium text-emerald-800">
            <span>Resolved</span>
            <CheckCircle2 className="h-4 w-4 text-emerald-700" />
          </div>
          <div className="mt-2 text-2xl font-bold text-emerald-950">{kpis?.resolved ?? '—'}</div>
          <div className="mt-1 text-[11px] text-emerald-700">Closed with citizen notification</div>
        </div>
      </div>

      {/* Filters */}
      <div className="mb-5 rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
        <div className="grid grid-cols-1 gap-3 md:grid-cols-12">
          <div className="relative md:col-span-4">
            <Search className="absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Search ID, summary, ward, or text..."
              className="w-full rounded-lg border border-slate-300 py-2 pr-3 pl-9 text-sm focus:border-emerald-700 focus:outline-none"
            />
          </div>

          <select
            value={department}
            onChange={(e) => {
              setDepartment(e.target.value);
              setPage(1);
            }}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm md:col-span-2"
          >
            {DEPARTMENTS.map((d) => (
              <option key={d} value={d}>
                {d === 'All' ? 'All Departments' : d}
              </option>
            ))}
          </select>

          <select
            value={urgency}
            onChange={(e) => {
              setUrgency(e.target.value);
              setPage(1);
            }}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm md:col-span-2"
          >
            {URGENCIES.map((u) => (
              <option key={u} value={u}>
                {u === 'All' ? 'All Urgencies' : u}
              </option>
            ))}
          </select>

          <select
            value={statusFilter}
            onChange={(e) => {
              setStatusFilter(e.target.value);
              setPage(1);
            }}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm md:col-span-2"
          >
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {s === 'All' ? 'All Statuses' : s}
              </option>
            ))}
          </select>

          <label className="flex cursor-pointer items-center justify-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700 md:col-span-2">
            <input
              type="checkbox"
              checked={needsReview}
              onChange={(e) => {
                setNeedsReview(e.target.checked);
                setPage(1);
              }}
              className="rounded border-slate-300 text-emerald-700"
            />
            Needs Review
          </label>
        </div>
      </div>

      {error && (
        <div className="mb-5 flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
          <AlertCircle className="h-4 w-4" />
          <span>{error}</span>
        </div>
      )}

      {/* Table */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-xs">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-4 py-3">Petition</th>
                <th className="px-4 py-3">Summary &amp; Location</th>
                <th className="px-4 py-3">Department</th>
                <th className="px-4 py-3">Urgency</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={6} className="py-12 text-center text-slate-500">
                    <Loader2 className="mx-auto mb-2 h-6 w-6 animate-spin text-emerald-700" />
                    Loading petitions...
                  </td>
                </tr>
              ) : !listData || listData.items.length === 0 ? (
                <tr>
                  <td colSpan={6} className="py-12 text-center text-slate-500">
                    No petitions match the selected filters.
                  </td>
                </tr>
              ) : (
                listData.items.map((item) => (
                  <tr key={item.petition_id} className="hover:bg-slate-50/80">
                    <td className="px-4 py-3.5 align-top whitespace-nowrap">
                      <div className="font-mono text-xs font-semibold text-emerald-800">{item.petition_id}</div>
                      <div className="mt-1 text-[11px] text-slate-500">{item.language_name}</div>
                      {item.duplicate_count > 0 && (
                        <div className="mt-1 inline-flex items-center gap-1 rounded bg-amber-50 px-1.5 py-0.5 text-[10px] font-semibold text-amber-800">
                          <CopyCheck className="h-3 w-3" />
                          {item.duplicate_count} similar
                        </div>
                      )}
                    </td>
                    <td className="max-w-md px-4 py-3.5 align-top">
                      <div className="font-medium text-slate-900 line-clamp-2">{item.summary}</div>
                      <div className="mt-1 text-xs text-slate-500">{item.location}</div>
                      {item.needs_human_review && (
                        <div className="mt-1.5">
                          <HumanReviewBadge />
                        </div>
                      )}
                    </td>
                    <td className="px-4 py-3.5 align-top whitespace-nowrap">
                      <DepartmentBadge department={item.assigned_department} />
                      <div className="mt-1 text-[11px] text-slate-500">
                        AI: {Math.round(item.department_confidence * 100)}%
                        {item.assigned_department !== item.predicted_department && (
                          <span className="ml-1 font-medium text-indigo-700">(Overridden)</span>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3.5 align-top whitespace-nowrap">
                      <UrgencyBadge urgency={item.final_urgency} />
                    </td>
                    <td className="px-4 py-3.5 align-top whitespace-nowrap">
                      <StatusBadge status={item.status} />
                    </td>
                    <td className="px-4 py-3.5 align-top text-right whitespace-nowrap">
                      <Link
                        to={`/clerk/petitions/${item.petition_id}`}
                        className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:border-emerald-400 hover:text-emerald-800"
                      >
                        <span>Inspect</span>
                        <ExternalLink className="h-3 w-3" />
                      </Link>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {listData && listData.total > 0 && (
          <div className="flex items-center justify-between border-t border-slate-200 bg-slate-50 px-4 py-3 text-xs text-slate-600">
            <span>
              Showing page <strong>{listData.page}</strong> of <strong>{listData.total_pages}</strong> ({listData.total}{' '}
              total)
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                className="inline-flex items-center gap-1 rounded border border-slate-300 bg-white px-2.5 py-1 hover:bg-slate-100 disabled:opacity-40"
              >
                <ChevronLeft className="h-3.5 w-3.5" />
                Prev
              </button>
              <button
                type="button"
                disabled={page >= listData.total_pages}
                onClick={() => setPage((p) => p + 1)}
                className="inline-flex items-center gap-1 rounded border border-slate-300 bg-white px-2.5 py-1 hover:bg-slate-100 disabled:opacity-40"
              >
                Next
                <ChevronRight className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
