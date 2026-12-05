import { useCallback, useEffect, useState } from 'react';
import { api } from './api/client';
import type { DashboardAnalytics, NavSection } from './types';
import { Layout } from './components/Layout';
import { DashboardPage } from './pages/DashboardPage';
import { CurriculumPage } from './pages/CurriculumPage';
import { LearnPage } from './pages/LearnPage';
import { PracticePage } from './pages/PracticePage';
import { WorkspacePage } from './pages/WorkspacePage';
import { ExaminationPage } from './pages/ExaminationPage';
import { ProgressPage } from './pages/ProgressPage';
import { MistakeNotebookPage } from './pages/MistakeNotebookPage';
import { ResourcesPage } from './pages/ResourcesPage';
import { SettingsPage } from './pages/SettingsPage';

export function App() {
  const [section, setSection] = useState<NavSection>('dashboard');
  const [theme, setTheme] = useState<'light' | 'dark'>('light');
  const [showNepali, setShowNepali] = useState(true);

  const [dashboard, setDashboard] = useState<DashboardAnalytics | null>(null);
  const [dashLoading, setDashLoading] = useState(true);

  const [selectedLessonId, setSelectedLessonId] = useState<string | null>(null);
  const [activeWorkspaceId, setActiveWorkspaceId] = useState<string | null>(null);
  const [practiceChapter, setPracticeChapter] = useState<string | null>(null);
  const [practiceMode, setPracticeMode] = useState<string | null>(null);
  const [backendError, setBackendError] = useState('');

  const refreshDashboard = useCallback(async () => {
    try {
      const data = await api.getDashboard();
      setDashboard(data);
      setBackendError('');
    } catch (err: any) {
      setBackendError(err?.message || 'Unable to connect to YETI MATH LAB backend API.');
    } finally {
      setDashLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshDashboard();
    api
      .getSettings()
      .then((res) => {
        const t = res.preferences?.theme === 'dark' ? 'dark' : 'light';
        setTheme(t);
        setShowNepali(res.preferences?.show_nepali_terms !== false);
      })
      .catch(() => {});
  }, [refreshDashboard]);

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') root.classList.add('dark');
    else root.classList.remove('dark');
  }, [theme]);

  const handleUpdatePrefs = async (prefs: { theme?: 'light' | 'dark'; show_nepali_terms?: boolean }) => {
    if (prefs.theme) setTheme(prefs.theme);
    if (typeof prefs.show_nepali_terms === 'boolean') setShowNepali(prefs.show_nepali_terms);
    try {
      await api.updateSettings(prefs);
    } catch {
      // Keep UI preference responsive even if backend hiccups
    }
  };

  const handleOpenLesson = (lessonId: string) => {
    setSelectedLessonId(lessonId);
    setSection('learn');
  };

  const handlePracticeChapter = (chapterId: string) => {
    setPracticeChapter(chapterId);
    setPracticeMode('guided');
    setSection('practice');
  };

  const handleStartWeaknessPractice = (chapterId?: string) => {
    setPracticeChapter(chapterId || null);
    setPracticeMode('weakness');
    setSection('practice');
  };

  const handleOpenQuestionInWorkspace = async (questionId: string) => {
    const ws = await api.openQuestionWorkspace(questionId);
    setActiveWorkspaceId(ws.id);
    setSection('workspace');
  };

  return (
    <Layout
      activeSection={section}
      onNavigate={(s) => {
        setSection(s);
        if (s === 'dashboard' || s === 'progress') refreshDashboard();
      }}
      theme={theme}
      onToggleTheme={() => handleUpdatePrefs({ theme: theme === 'light' ? 'dark' : 'light' })}
      openMistakesCount={dashboard?.summary.open_mistakes || 0}
    >
      {backendError && (
        <div className="mb-4 rounded-xl border border-[var(--status-error)] bg-[var(--status-error-bg)] px-4 py-3 text-xs text-[var(--status-error)] flex items-center justify-between gap-2">
          <span>Backend connection issue: {backendError}</span>
          <button type="button" onClick={refreshDashboard} className="underline font-bold">
            Retry
          </button>
        </div>
      )}

      {section === 'dashboard' && (
        <DashboardPage
          data={dashboard}
          loading={dashLoading}
          onNavigate={setSection}
          onOpenLesson={handleOpenLesson}
          onStartWeaknessPractice={handleStartWeaknessPractice}
        />
      )}

      {section === 'curriculum' && (
        <CurriculumPage
          onOpenLesson={handleOpenLesson}
          onPracticeChapter={handlePracticeChapter}
          showNepali={showNepali}
        />
      )}

      {section === 'learn' && (
        <LearnPage
          selectedLessonId={selectedLessonId}
          onSelectLesson={setSelectedLessonId}
          onPracticeChapter={handlePracticeChapter}
          onProgressUpdated={refreshDashboard}
          showNepali={showNepali}
        />
      )}

      {section === 'practice' && (
        <PracticePage
          initialChapterId={practiceChapter}
          initialMode={practiceMode}
          onOpenQuestionInWorkspace={handleOpenQuestionInWorkspace}
          onProgressUpdated={refreshDashboard}
        />
      )}

      {section === 'workspace' && (
        <WorkspacePage
          activeWorkspaceId={activeWorkspaceId}
          onSelectWorkspaceId={setActiveWorkspaceId}
          onProgressUpdated={refreshDashboard}
          showNepali={showNepali}
        />
      )}

      {section === 'examination' && (
        <ExaminationPage
          onOpenQuestionInWorkspace={handleOpenQuestionInWorkspace}
          onProgressUpdated={refreshDashboard}
        />
      )}

      {section === 'progress' && (
        <ProgressPage data={dashboard} onStartWeaknessPractice={handleStartWeaknessPractice} />
      )}

      {section === 'mistakes' && (
        <MistakeNotebookPage
          onOpenQuestionInWorkspace={handleOpenQuestionInWorkspace}
          onStartWeaknessPractice={handleStartWeaknessPractice}
          onProgressUpdated={refreshDashboard}
        />
      )}

      {section === 'resources' && <ResourcesPage />}

      {section === 'settings' && (
        <SettingsPage
          theme={theme}
          showNepali={showNepali}
          onUpdatePrefs={handleUpdatePrefs}
          onDataChanged={refreshDashboard}
        />
      )}
    </Layout>
  );
}

export default App;
