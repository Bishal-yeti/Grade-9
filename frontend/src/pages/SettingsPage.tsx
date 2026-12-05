import React, { useEffect, useState } from 'react';
import { Download, Upload, Trash2, Shield, Cpu } from 'lucide-react';
import { api } from '../api/client';

interface SettingsPageProps {
  theme: 'light' | 'dark';
  showNepali: boolean;
  onUpdatePrefs: (prefs: { theme?: 'light' | 'dark'; show_nepali_terms?: boolean }) => void;
  onDataChanged: () => void;
}

export const SettingsPage: React.FC<SettingsPageProps> = ({
  theme,
  showNepali,
  onUpdatePrefs,
  onDataChanged,
}) => {
  const [settingsData, setSettingsData] = useState<Record<string, any> | null>(null);
  const [providerChoice, setProviderChoice] = useState<string>('deterministic');
  const [statusMsg, setStatusMsg] = useState('');

  const loadSettings = () => {
    api.getSettings().then((res) => {
      setSettingsData(res);
      setProviderChoice(res.preferences?.ai_provider_override || res.ai_provider?.active_provider || 'deterministic');
    });
  };

  useEffect(() => {
    loadSettings();
  }, []);

  const handleSaveProvider = async (val: string) => {
    setProviderChoice(val);
    const updated = await api.updateSettings({ ai_provider_override: val });
    setSettingsData(updated);
    setStatusMsg(`AI Provider preference updated to: ${val}`);
  };

  const handleExportJson = async () => {
    const data = await api.exportData();
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `yeti-math-lab-backup-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
    setStatusMsg('Personal study data backup exported as JSON.');
  };

  const handleImportJson = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = JSON.parse(text);
      const res = await api.importData(parsed);
      setStatusMsg(`Backup restored cleanly (${res.counts.workspaces} workspaces, ${res.counts.lesson_progress} lessons).`);
      onDataChanged();
    } catch (err: any) {
      setStatusMsg(`Import failed: ${err.message}`);
    }
  };

  const handleDeletePersonalData = async () => {
    if (!window.confirm('Delete ALL your personal progress, saved notebooks, exam results, and mistake history? The official CDC curriculum will remain intact.')) {
      return;
    }
    const res = await api.deletePersonalData();
    setStatusMsg(res.message);
    onDataChanged();
  };

  return (
    <div className="space-y-6 max-w-3xl" data-testid="settings-page">
      <header>
        <p className="text-xs font-semibold uppercase tracking-wider text-[var(--accent-primary)]">
          Preferences, AI Engine & Local Data Privacy
        </p>
        <h1 className="text-2xl font-extrabold tracking-tight">Settings & Data Security</h1>
      </header>

      {statusMsg && (
        <div className="rounded-lg bg-[var(--accent-soft)] text-[var(--accent-primary)] px-4 py-2.5 text-xs font-semibold">
          {statusMsg}
        </div>
      )}

      {/* Display & Study Preferences */}
      <section className="yeti-card p-5 space-y-4">
        <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)]">Appearance & Bilingual Study</h2>
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-semibold">Color Theme</p>
            <p className="text-xs text-[var(--text-muted)]">Clean light paper or low-glare dark slate theme.</p>
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => onUpdatePrefs({ theme: 'light' })}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${theme === 'light' ? 'yeti-btn-primary' : 'yeti-btn-secondary'}`}
            >
              Light
            </button>
            <button
              type="button"
              onClick={() => onUpdatePrefs({ theme: 'dark' })}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${theme === 'dark' ? 'yeti-btn-primary' : 'yeti-btn-secondary'}`}
            >
              Dark
            </button>
          </div>
        </div>

        <div className="flex items-center justify-between border-t border-[var(--border-subtle)] pt-3">
          <div>
            <p className="text-sm font-semibold">Show Nepali Mathematical Terminology (नेपाली शब्दावली)</p>
            <p className="text-xs text-[var(--text-muted)]">Display official CDC Nepali terms alongside English explanations.</p>
          </div>
          <input
            type="checkbox"
            checked={showNepali}
            onChange={(e) => onUpdatePrefs({ show_nepali_terms: e.target.checked })}
            className="w-4 h-4 accent-[var(--accent-primary)]"
          />
        </div>
      </section>

      {/* Modular AI Provider Architecture */}
      <section className="yeti-card p-5 space-y-3">
        <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)] flex items-center gap-1.5">
          <Cpu className="w-4 h-4 text-[var(--accent-primary)]" /> AI & Symbolic Verification Provider
        </h2>
        <p className="text-xs text-[var(--text-secondary)]">
          API keys are NEVER hardcoded or stored in the browser — configure them safely in your backend <code>.env</code> file. Mathematical correctness is always verified deterministically via SymPy.
        </p>
        <div className="flex flex-wrap gap-2">
          {['deterministic', 'openai', 'gemini', 'ollama'].map((prov) => (
            <button
              key={prov}
              type="button"
              onClick={() => handleSaveProvider(prov)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold capitalize ${
                providerChoice === prov ? 'yeti-btn-primary' : 'yeti-btn-secondary'
              }`}
            >
              {prov === 'deterministic' ? 'Deterministic SymPy (Local)' : prov}
            </button>
          ))}
        </div>
        {settingsData?.ai_provider && (
          <div className="rounded-lg bg-[var(--bg-subtle)] border border-[var(--border-subtle)] p-3 text-xs space-y-1">
            <p>
              <strong>Active Mode:</strong> <code className="font-mono">{settingsData.ai_provider.mode}</code> ·{' '}
              <strong>Model:</strong> <code className="font-mono">{settingsData.ai_provider.model}</code>
            </p>
            <p className="text-[var(--text-secondary)]">{settingsData.ai_provider.notice}</p>
          </div>
        )}
      </section>

      {/* Privacy, Backup Export / Import & Data Deletion */}
      <section className="yeti-card p-5 space-y-4">
        <h2 className="text-sm font-bold uppercase tracking-wider text-[var(--text-secondary)] flex items-center gap-1.5">
          <Shield className="w-4 h-4 text-[var(--accent-primary)]" /> Privacy, Backup & Data Control
        </h2>
        <p className="text-xs text-[var(--text-secondary)]">{settingsData?.privacy_notice}</p>
        <div className="flex flex-wrap gap-2.5">
          <button type="button" onClick={handleExportJson} className="yeti-btn-secondary px-4 py-2 text-xs flex items-center gap-1.5">
            <Download className="w-3.5 h-3.5" /> Export Study Data (JSON)
          </button>
          <label className="yeti-btn-secondary px-4 py-2 text-xs flex items-center gap-1.5 cursor-pointer">
            <Upload className="w-3.5 h-3.5" /> Import Backup (JSON)
            <input type="file" accept="application/json" onChange={handleImportJson} className="hidden" />
          </label>
          <button
            type="button"
            onClick={handleDeletePersonalData}
            className="px-4 py-2 rounded-lg text-xs font-semibold bg-[var(--status-error-bg)] text-[var(--status-error)] border border-[var(--status-error)]/40 flex items-center gap-1.5"
          >
            <Trash2 className="w-3.5 h-3.5" /> Delete All Personal Data
          </button>
        </div>
      </section>
    </div>
  );
};
