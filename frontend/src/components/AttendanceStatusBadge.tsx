import React from 'react';

interface AttendanceStatusBadgeProps {
  status: string;
  size?: 'sm' | 'md';
}

export const AttendanceStatusBadge: React.FC<AttendanceStatusBadgeProps> = ({ status, size = 'md' }) => {
  const normStatus = (status || 'absent').toLowerCase();

  const styles: Record<string, string> = {
    present: 'bg-emerald-50 text-emerald-700 border-emerald-200/80',
    late: 'bg-amber-50 text-amber-700 border-amber-200/80',
    absent: 'bg-rose-50 text-rose-700 border-rose-200/80',
    excused: 'bg-blue-50 text-blue-700 border-blue-200/80',
    pending_verification: 'bg-purple-50 text-purple-700 border-purple-200/80',
    already_marked: 'bg-emerald-50 text-emerald-800 border-emerald-300',
    rejected_spoof: 'bg-red-100 text-red-900 border-red-300 font-bold',
    unknown: 'bg-slate-100 text-slate-700 border-slate-200',
  };

  const labels: Record<string, string> = {
    present: 'Present',
    late: 'Late Arrival',
    absent: 'Absent',
    excused: 'Excused',
    pending_verification: 'Pending Review',
    already_marked: 'Already Marked',
    rejected_spoof: 'Spoof Rejected',
    unknown: 'Unrecognized',
  };

  const currentStyle = styles[normStatus] || 'bg-slate-100 text-slate-700 border-slate-200';
  const label = labels[normStatus] || status.toUpperCase();

  const sizeClass = size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-2.5 py-1 text-xs font-semibold';

  return (
    <span className={`inline-flex items-center rounded-full border ${sizeClass} ${currentStyle}`}>
      <span className="w-1.5 h-1.5 rounded-full mr-1.5 bg-current opacity-80" />
      {label}
    </span>
  );
};

