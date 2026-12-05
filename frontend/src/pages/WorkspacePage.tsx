import React, { useEffect, useState } from 'react';
import { Plus, FolderOpen, Trash2, BookOpen } from 'lucide-react';
import { api } from '../api/client';
import type { Question, WorkspaceDetail, WorkspaceSummary } from '../types';
import { WorkspacePanel } from '../components/WorkspacePanel';

interface WorkspacePageProps {
  activeWorkspaceId: string | null;
  onSelectWorkspaceId: (id: string | null) => void;
  onProgressUpdated: () => void;
  showNepali?: boolean;
}

export const WorkspacePage: React.FC<WorkspacePageProps> = ({
  activeWorkspaceId,
  onSelectWorkspaceId,
  onProgressUpdated,
  showNepali = true,
}) => {
  const [list, setList] = useState<WorkspaceSummary[]>([]);
  const [activeWs, setActiveWs] = useState<WorkspaceDetail | null>(null);
  const [curatedQuestions, setCuratedQuestions] = useState<Question[]>([]);
  const [loading, setLoading] = useState(true);
  const [newTitle, setNewTitle] = useState('');

  const refreshList = async () => {
    const items = await api.listWorkspaces();
    setList(items);
    return items;
  };

  useEffect(() => {
    Promise.all([api.listWorkspaces(), api.listQuestions({ question_type: 'mixed' })])
      .then(([wsList, qs]) => {
        setList(wsList);
        const sortedQs = [...qs].sort((a, b) => Number(a.is_generated) - Number(b.is_generated) || a.id.localeCompare(b.id));
        setCuratedQuestions(sortedQs);
        if (activeWorkspaceId) {
          return api.getWorkspace(activeWorkspaceId).then(setActiveWs);
        } else if (wsList.length > 0) {
          onSelectWorkspaceId(wsList[0].id);
          return api.getWorkspace(wsList[0].id).then(setActiveWs);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (!activeWorkspaceId) return;
    if (activeWs?.id === activeWorkspaceId) return;
    api.getWorkspace(activeWorkspaceId).then((ws) => {
      setActiveWs(ws);
      refreshList();
    });
  }, [activeWorkspaceId]);

  const handleCreateBlank = async () => {
    const ws = await api.createWorkspace({ title: newTitle.trim() || 'Grade 9 Math Scratchpad' });
    setNewTitle('');
    setActiveWs(ws);
    onSelectWorkspaceId(ws.id);
    await refreshList();
  };

  const handleOpenQuestion = async (qId: string) => {
    const ws = await api.openQuestionWorkspace(qId);
    setActiveWs(ws);
    onSelectWorkspaceId(ws.id);
    await refreshList();
  };

  const handleDelete = async (id: string) => {
    await api.deleteWorkspace(id);
    const remaining = await refreshList();
    if (activeWs?.id === id) {
      if (remaining.length > 0) {
        onSelectWorkspaceId(remaining[0].id);
        const next = await api.getWorkspace(remaining[0].id);
        setActiveWs(next);
      } else {
        setActiveWs(null);
        onSelectWorkspaceId(null);
      }
    }
  };

  return (
    <div className="space-y-4" data-testid="workspace-page">
      <header className="flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-[var(--accent-primary)]">
            Interactive Digital Mathematics Notebook
          </p>
          <h1 className="text-2xl font-extrabold tracking-tight">Mathematics Workspace</h1>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <input
            type="text"
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
            placeholder="New notebook title..."
            className="yeti-input text-xs w-48"
          />
          <button
            type="button"
            id="create-blank-workspace-btn"
            onClick={handleCreateBlank}
            className="yeti-btn-primary px-3 py-2 text-xs flex items-center gap-1"
          >
            <Plus className="w-3.5 h-3.5" /> New Notebook
          </button>
          <select
            aria-label="Open a CDC Grade 9 Question in Workspace"
            defaultValue=""
            onChange={(e) => {
              if (e.target.value) {
                handleOpenQuestion(e.target.value);
                e.target.value = '';
              }
            }}
            className="yeti-input text-xs max-w-xs"
          >
            <option value="">+ Open Question-Linked Workspace...</option>
            {curatedQuestions.map((q) => (
              <option key={q.id} value={q.id}>
                [{q.exam_group} · {q.marks}m] {q.subtopic.slice(0, 46)}
              </option>
            ))}
          </select>
        </div>
      </header>

      {/* Saved Notebooks Switcher Strip */}
      <div className="yeti-card p-3">
        <div className="flex items-center gap-2 overflow-x-auto pb-1">
          <span className="text-xs font-semibold text-[var(--text-muted)] shrink-0 flex items-center gap-1">
            <FolderOpen className="w-3.5 h-3.5" /> Saved Work ({list.length}):
          </span>
          {list.length === 0 ? (
            <span className="text-xs text-[var(--text-muted)]">
              Create a blank notebook or pick a Grade 9 question above to start writing!
            </span>
          ) : (
            list.map((item) => (
              <div
                key={item.id}
                className={`flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs shrink-0 ${
                  activeWs?.id === item.id
                    ? 'border-[var(--accent-primary)] bg-[var(--accent-soft)] text-[var(--accent-primary)] font-semibold'
                    : 'border-[var(--border-subtle)] bg-[var(--bg-subtle)] text-[var(--text-secondary)]'
                }`}
              >
                <button
                  type="button"
                  onClick={async () => {
                    onSelectWorkspaceId(item.id);
                    const ws = await api.getWorkspace(item.id);
                    setActiveWs(ws);
                  }}
                  className="max-w-[200px] truncate"
                >
                  {item.title}
                </button>
                <button
                  type="button"
                  title="Delete Notebook"
                  onClick={() => handleDelete(item.id)}
                  className="text-[var(--text-muted)] hover:text-[var(--status-error)]"
                >
                  <Trash2 className="w-3 h-3" />
                </button>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Main Resizable Workspace */}
      {loading ? (
        <div className="h-96 rounded-xl bg-[var(--bg-subtle)] animate-pulse" />
      ) : activeWs ? (
        <WorkspacePanel
          workspace={activeWs}
          showNepali={showNepali}
          onWorkspaceChange={(updated) => {
            setActiveWs(updated);
            refreshList();
            onProgressUpdated();
          }}
        />
      ) : (
        <div className="yeti-card p-10 text-center space-y-3">
          <BookOpen className="w-10 h-10 mx-auto text-[var(--accent-primary)]" />
          <h2 className="text-lg font-bold">Start Your Interactive Mathematics Notebook</h2>
          <p className="text-sm text-[var(--text-secondary)] max-w-lg mx-auto">
            Solve CDC Grade 9 Optional Mathematics problems with freehand handwriting, LaTeX equations,
            structured steps, SymPy symbolic verification, direct red/green annotations, and PDF export.
          </p>
          <div className="flex flex-wrap justify-center gap-2 pt-2">
            <button
              type="button"
              onClick={() => handleOpenQuestion('q-cdc-wca-2')}
              className="yeti-btn-primary px-4 py-2 text-sm"
            >
              Open CDC Model Q2 (Function & Inequality)
            </button>
            <button type="button" onClick={handleCreateBlank} className="yeti-btn-secondary px-4 py-2 text-sm">
              Open Blank Scratchpad
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
