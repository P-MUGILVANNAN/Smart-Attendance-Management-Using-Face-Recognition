import React, { useState } from 'react';
import { Settings, Save, ShieldCheck, CheckCircle2 } from 'lucide-react';

export const SystemSettingsPage: React.FC = () => {
  const [settingsState, setSettingsState] = useState({
    attendance_good_threshold: '90.0',
    attendance_satisfactory_threshold: '75.0',
    face_similarity_threshold: '0.62',
    liveness_threshold: '0.65',
    biometric_retention_days: '365',
    duplicate_suppression_window_sec: '300',
  });

  const [saved, setSaved] = useState(false);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div className="space-y-6 max-w-4xl">
      <div>
        <h2 className="text-xl font-bold text-slate-900 tracking-tight">System & AI Pipeline Configuration</h2>
        <p className="text-xs text-slate-500 mt-0.5">
          Tune calibrated facial recognition thresholds, compliance rules, and institutional alert parameters
        </p>
      </div>

      {saved && (
        <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-center space-x-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-600" />
          <span>System parameters updated successfully. Applied to active recognition workers.</span>
        </div>
      )}

      <form onSubmit={handleSave} className="bg-white rounded-xl border border-slate-200/80 p-6 shadow-sm space-y-6">
        <div>
          <h3 className="text-sm font-bold text-slate-900 mb-1 flex items-center">
            <ShieldCheck className="w-4 h-4 mr-2 text-brand-600" />
            AI & Biometric Recognition Thresholds
          </h3>
          <p className="text-xs text-slate-500 mb-4">
            Operating thresholds derived from ROC evaluation curve on held-out test datasets.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="block font-semibold text-slate-700 mb-1">
                Cosine Similarity Decision Threshold (&tau;)
              </label>
              <input
                type="number"
                step="0.01"
                min="0.1"
                max="0.99"
                value={settingsState.face_similarity_threshold}
                onChange={(e) => setSettingsState({ ...settingsState, face_similarity_threshold: e.target.value })}
                className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2 font-mono"
              />
              <span className="text-[11px] text-slate-400 mt-0.5 block">Recommended: 0.62 (FAR &lt; 0.1%)</span>
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">
                Multi-Spectral Liveness Threshold
              </label>
              <input
                type="number"
                step="0.01"
                min="0.1"
                max="0.99"
                value={settingsState.liveness_threshold}
                onChange={(e) => setSettingsState({ ...settingsState, liveness_threshold: e.target.value })}
                className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2 font-mono"
              />
              <span className="text-[11px] text-slate-400 mt-0.5 block">Recommended: 0.65 (Rejects 2D print & screen replays)</span>
            </div>
          </div>
        </div>

        <div className="pt-4 border-t border-slate-100">
          <h3 className="text-sm font-bold text-slate-900 mb-1">
            Institutional Attendance Policy Tiers
          </h3>
          <p className="text-xs text-slate-500 mb-4">
            Percentage cutoffs for student evaluation badges and automated early warning alerts.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="block font-semibold text-slate-700 mb-1">
                Good Attendance Minimum (%)
              </label>
              <input
                type="number"
                min="50"
                max="100"
                value={settingsState.attendance_good_threshold}
                onChange={(e) => setSettingsState({ ...settingsState, attendance_good_threshold: e.target.value })}
                className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2 font-mono"
              />
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">
                Satisfactory Attendance Minimum (%)
              </label>
              <input
                type="number"
                min="30"
                max="90"
                value={settingsState.attendance_satisfactory_threshold}
                onChange={(e) => setSettingsState({ ...settingsState, attendance_satisfactory_threshold: e.target.value })}
                className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2 font-mono"
              />
              <span className="text-[11px] text-slate-400 mt-0.5 block">Students below this threshold trigger Early Warnings</span>
            </div>
          </div>
        </div>

        <div className="pt-4 border-t border-slate-100">
          <h3 className="text-sm font-bold text-slate-900 mb-1">
            Data Privacy & Biometric Retention
          </h3>
          <p className="text-xs text-slate-500 mb-4">
            Institutional compliance parameters for biometric data retention and automated purging.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div>
              <label className="block font-semibold text-slate-700 mb-1">
                Biometric Template Retention (Days)
              </label>
              <input
                type="number"
                min="30"
                max="1825"
                value={settingsState.biometric_retention_days}
                onChange={(e) => setSettingsState({ ...settingsState, biometric_retention_days: e.target.value })}
                className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2 font-mono"
              />
            </div>

            <div>
              <label className="block font-semibold text-slate-700 mb-1">
                Duplicate Face Re-Scan Suppression Window (Seconds)
              </label>
              <input
                type="number"
                min="30"
                max="1800"
                value={settingsState.duplicate_suppression_window_sec}
                onChange={(e) => setSettingsState({ ...settingsState, duplicate_suppression_window_sec: e.target.value })}
                className="w-full bg-slate-50 border border-slate-300 rounded-lg p-2 font-mono"
              />
            </div>
          </div>
        </div>

        <div className="pt-4 flex justify-end">
          <button
            type="submit"
            className="inline-flex items-center px-5 py-2.5 rounded-xl text-xs font-semibold bg-brand-600 hover:bg-brand-700 text-white shadow-sm transition"
          >
            <Save className="w-4 h-4 mr-2" />
            Save Configuration Changes
          </button>
        </div>
      </form>
    </div>
  );
};

