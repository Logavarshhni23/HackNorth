import React from 'react';
import {
  AlertOctagon,
  AlertTriangle,
  CheckCircle2,
  Clock,
  Droplets,
  Flame,
  HeartPulse,
  ShieldAlert,
  Trash2,
  Truck,
  Zap,
} from 'lucide-react';
import type { Department, PetitionStatus, Urgency } from '../types';

export const UrgencyBadge: React.FC<{ urgency: Urgency }> = ({ urgency }) => {
  const styles: Record<Urgency, string> = {
    Critical: 'bg-red-50 text-red-700 border-red-200 ring-red-600/10',
    High: 'bg-amber-50 text-amber-800 border-amber-200 ring-amber-600/10',
    Medium: 'bg-sky-50 text-sky-700 border-sky-200 ring-sky-600/10',
    Low: 'bg-slate-100 text-slate-700 border-slate-200 ring-slate-500/10',
  };
  const icons: Record<Urgency, React.ReactNode> = {
    Critical: <Flame className="h-3.5 w-3.5" />,
    High: <AlertTriangle className="h-3.5 w-3.5" />,
    Medium: <Clock className="h-3.5 w-3.5" />,
    Low: <CheckCircle2 className="h-3.5 w-3.5" />,
  };
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold ${styles[urgency]}`}
    >
      {icons[urgency]}
      {urgency}
    </span>
  );
};

export const StatusBadge: React.FC<{ status: PetitionStatus }> = ({ status }) => {
  const styles: Record<PetitionStatus, string> = {
    Submitted: 'bg-slate-100 text-slate-700 border-slate-200',
    'Under Review': 'bg-indigo-50 text-indigo-700 border-indigo-200',
    Assigned: 'bg-blue-50 text-blue-700 border-blue-200',
    'In Progress': 'bg-amber-50 text-amber-800 border-amber-200',
    Resolved: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    Rejected: 'bg-rose-50 text-rose-700 border-rose-200',
  };
  return (
    <span className={`inline-flex items-center rounded-md border px-2.5 py-0.5 text-xs font-medium ${styles[status]}`}>
      {status}
    </span>
  );
};

export const DepartmentBadge: React.FC<{ department: Department }> = ({ department }) => {
  const icons: Record<Department, React.ReactNode> = {
    Water: <Droplets className="h-3.5 w-3.5 text-cyan-600" />,
    Roads: <Truck className="h-3.5 w-3.5 text-stone-600" />,
    Electricity: <Zap className="h-3.5 w-3.5 text-yellow-600" />,
    Sanitation: <Trash2 className="h-3.5 w-3.5 text-emerald-600" />,
    Health: <HeartPulse className="h-3.5 w-3.5 text-rose-600" />,
    Police: <ShieldAlert className="h-3.5 w-3.5 text-indigo-600" />,
  };
  return (
    <span className="inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-white px-2.5 py-0.5 text-xs font-medium text-slate-800 shadow-2xs">
      {icons[department]}
      {department}
    </span>
  );
};

export const HumanReviewBadge: React.FC = () => (
  <span className="inline-flex items-center gap-1 rounded-md border border-orange-200 bg-orange-50 px-2 py-0.5 text-xs font-medium text-orange-800">
    <AlertOctagon className="h-3 w-3" />
    Needs Review
  </span>
);
