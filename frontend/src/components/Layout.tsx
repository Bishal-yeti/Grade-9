import React, { useState } from 'react';
import {
  LayoutDashboard,
  BookMarked,
  GraduationCap,
  Dumbbell,
  PenTool,
  ClipboardCheck,
  TrendingUp,
  AlertTriangle,
  Library,
  Settings,
  Sun,
  Moon,
  Menu,
  X,
  Mountain,
} from 'lucide-react';
import type { NavSection } from '../types';

interface LayoutProps {
  activeSection: NavSection;
  onNavigate: (section: NavSection) => void;
  theme: 'light' | 'dark';
  onToggleTheme: () => void;
  openMistakesCount?: number;
  children: React.ReactNode;
}

const NAV_ITEMS: Array<{ id: NavSection; label: string; icon: React.ComponentType<{ className?: string }> }> = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'curriculum', label: 'Curriculum', icon: BookMarked },
  { id: 'learn', label: 'Learn', icon: GraduationCap },
  { id: 'practice', label: 'Practice', icon: Dumbbell },
  { id: 'workspace', label: 'Mathematics Workspace', icon: PenTool },
  { id: 'examination', label: 'Examination', icon: ClipboardCheck },
  { id: 'progress', label: 'Progress', icon: TrendingUp },
  { id: 'mistakes', label: 'Mistake Notebook', icon: AlertTriangle },
  { id: 'resources', label: 'Resources', icon: Library },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export const Layout: React.FC<LayoutProps> = ({
  activeSection,
  onNavigate,
  theme,
  onToggleTheme,
  openMistakesCount = 0,
  children,
}) => {
  const [mobileOpen, setMobileOpen] = useState(false);

  const navContent = (
    <div className="flex flex-col h-full">
      <div className="px-4 py-5 border-b border-[var(--border-subtle)] flex items-center gap-3">
        <div className="w-9 h-9 rounded-lg bg-[var(--accent-primary)] flex items-center justify-center text-white dark:text-[#06211e] shrink-0">
          <Mountain className="w-5 h-5" />
        </div>
        <div className="min-w-0">
          <div className="text-sm font-extrabold tracking-tight text-[var(--text-primary)] truncate">
            YETI MATH LAB
          </div>
          <div className="text-[11px] font-medium text-[var(--text-muted)] truncate">
            Nepal Grade 9 Opt. Math
          </div>
        </div>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto" aria-label="Main navigation">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = activeSection === item.id;
          return (
            <button
              key={item.id}
              type="button"
              id={`nav-${item.id}`}
              onClick={() => {
                onNavigate(item.id);
                setMobileOpen(false);
              }}
              className={`w-full flex items-center justify-between gap-2.5 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors text-left ${
                active
                  ? 'bg-[var(--accent-soft)] text-[var(--accent-primary)] font-semibold'
                  : 'text-[var(--text-secondary)] hover:bg-[var(--bg-subtle)] hover:text-[var(--text-primary)]'
              }`}
            >
              <span className="flex items-center gap-2.5 truncate">
                <Icon className="w-4 h-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </span>
              {item.id === 'mistakes' && openMistakesCount > 0 && (
                <span className="px-1.5 py-0.5 text-[11px] font-bold rounded-full bg-[var(--accent-warm-soft)] text-[var(--accent-warm)]">
                  {openMistakesCount}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      <div className="p-3 border-t border-[var(--border-subtle)] space-y-2">
        <button
          type="button"
          onClick={onToggleTheme}
          id="theme-toggle-btn"
          className="yeti-btn-secondary w-full px-3 py-2 text-xs flex items-center justify-center gap-2"
        >
          {theme === 'light' ? <Moon className="w-3.5 h-3.5" /> : <Sun className="w-3.5 h-3.5" />}
          {theme === 'light' ? 'Switch to Dark Theme' : 'Switch to Light Theme'}
        </button>
        <p className="text-[10px] text-center text-[var(--text-muted)]">
          CDC 2081 Curriculum · 2082/04/16 Grid
        </p>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-[var(--bg-app)] text-[var(--text-primary)]">
      {/* Desktop Sidebar */}
      <aside className="hidden md:flex md:w-64 md:flex-col md:fixed md:inset-y-0 bg-[var(--bg-surface)] border-r border-[var(--border-subtle)] z-20">
        {navContent}
      </aside>

      {/* Mobile / Tablet Header & Drawer */}
      <div className="md:hidden fixed top-0 inset-x-0 h-14 bg-[var(--bg-surface)] border-b border-[var(--border-subtle)] px-4 flex items-center justify-between z-30">
        <div className="flex items-center gap-2">
          <Mountain className="w-5 h-5 text-[var(--accent-primary)]" />
          <span className="font-bold text-sm">YETI MATH LAB</span>
        </div>
        <button
          type="button"
          onClick={() => setMobileOpen((o) => !o)}
          aria-label="Toggle Menu"
          className="p-2 rounded-lg bg-[var(--bg-subtle)]"
        >
          {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {mobileOpen && (
        <div className="md:hidden fixed inset-0 z-40 flex">
          <div className="w-64 bg-[var(--bg-surface)] border-r border-[var(--border-subtle)] h-full shadow-xl">
            {navContent}
          </div>
          <div className="flex-1 bg-black/40" onClick={() => setMobileOpen(false)} />
        </div>
      )}

      {/* Main Content Area */}
      <main className="flex-1 md:pl-64 pt-14 md:pt-0 min-w-0">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </div>
      </main>
    </div>
  );
};
