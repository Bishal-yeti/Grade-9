import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { EquationEditor } from '../components/EquationEditor';

describe('EquationEditor', () => {
  it('inserts template snippets, updates KaTeX preview, and emits LaTeX on insert', () => {
    const onInsert = vi.fn();
    render(<EquationEditor onInsert={onInsert} insertLabel="Add Equation" />);

    fireEvent.click(screen.getByTitle('Fraction'));
    const input = screen.getByLabelText('Equation LaTeX input') as HTMLInputElement;
    expect(input.value).toContain('\\frac{a}{b}');

    const preview = screen.getByTestId('equation-preview');
    expect(preview.querySelector('.katex')).toBeTruthy();

    fireEvent.click(screen.getByRole('button', { name: 'Add Equation' }));
    expect(onInsert).toHaveBeenCalledWith('\\frac{a}{b}');
  });
});
