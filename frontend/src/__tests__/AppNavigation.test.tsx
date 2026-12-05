import { describe, it, expect, vi } from 'vitest';
import '@testing-library/jest-dom/vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { Layout } from '../components/Layout';

describe('Layout Navigation & Theme Toggle', () => {
  it('renders all 10 primary navigation sections and switches active section', () => {
    const onNav = vi.fn();
    const onTheme = vi.fn();
    render(
      <Layout activeSection="dashboard" onNavigate={onNav} theme="light" onToggleTheme={onTheme} openMistakesCount={3}>
        <div>Child Content</div>
      </Layout>
    );

    const expectedLabels = [
      'Dashboard',
      'Curriculum',
      'Learn',
      'Practice',
      'Mathematics Workspace',
      'Examination',
      'Progress',
      'Mistake Notebook',
      'Resources',
      'Settings',
    ];
    for (const label of expectedLabels) {
      expect(screen.getByText(label)).toBeInTheDocument();
    }

    fireEvent.click(screen.getByText('Mathematics Workspace'));
    expect(onNav).toHaveBeenCalledWith('workspace');

    fireEvent.click(screen.getByText('Switch to Dark Theme'));
    expect(onTheme).toHaveBeenCalled();
  });
});
