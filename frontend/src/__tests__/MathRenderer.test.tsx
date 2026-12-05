import { describe, it, expect } from 'vitest';
import '@testing-library/jest-dom/vitest';
import { render } from '@testing-library/react';
import { MathBlock, MathText } from '../components/MathRenderer';

describe('MathRenderer (KaTeX)', () => {
  it('renders LaTeX expressions into KaTeX markup', () => {
    const { container } = render(<MathBlock latex="\\frac{1}{1 - \\sqrt{3}}" />);
    expect(container.querySelector('.katex')).toBeTruthy();
  });

  it('parses mixed English prose and inline LaTeX cleanly', () => {
    const { container, getByText } = render(
      <MathText text="Solve $2x + 3 = 0$ for Grade 9." />
    );
    expect(getByText(/Solve/)).toBeInTheDocument();
    expect(container.querySelector('.katex')).toBeTruthy();
  });
});
