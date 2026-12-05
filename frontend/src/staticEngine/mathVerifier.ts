/**
 * Deterministic Browser-Side Mathematical Verification Engine (Static Mode).
 * Mirrors the Python SymPy verifier for 100% serverless operation on Hugging Face Static Spaces.
 * Supports LaTeX normalization, multi-point algebraic/trig/radical equivalence,
 * scaled equation equivalence, matrices, vectors, ordered pairs, MCQs, and step transitions.
 */

export interface StaticVerifyResult {
  is_equivalent: boolean;
  confidence: 'verified' | 'uncertain' | 'invalid_syntax';
  verifier_used: string;
  student_normalized: string;
  expected_normalized: string;
  details: string;
  error_category: string;
}

const KNOWN_VARS = ['theta', 'x', 'y', 'z', 'a', 'b', 'c', 'k', 'm', 'n', 'p', 'q', 'r', 't'];

function replaceLatexFrac(input: string): string {
  let expr = input;
  const regex = /\\d?frac\s*\{/;
  while (true) {
    const match = regex.exec(expr);
    if (!match) break;
    const start = match.index;
    let idx = start + match[0].length;
    let depth = 1;
    let num = '';
    while (idx < expr.length && depth > 0) {
      const ch = expr[idx];
      if (ch === '{') depth++;
      else if (ch === '}') {
        depth--;
        if (depth === 0) {
          idx++;
          break;
        }
      }
      if (depth > 0) num += ch;
      idx++;
    }
    while (idx < expr.length && /\s/.test(expr[idx])) idx++;
    if (expr[idx] !== '{') break;
    idx++;
    depth = 1;
    let den = '';
    while (idx < expr.length && depth > 0) {
      const ch = expr[idx];
      if (ch === '{') depth++;
      else if (ch === '}') {
        depth--;
        if (depth === 0) {
          idx++;
          break;
        }
      }
      if (depth > 0) den += ch;
      idx++;
    }
    expr = expr.slice(0, start) + `((${num})/(${den}))` + expr.slice(idx);
  }
  return expr;
}

function replaceLatexSqrt(input: string): string {
  let expr = input.replace(/\\sqrt\s*\[([^\]]+)\]\s*\{([^}]+)\}/g, '(($2)**(1/($1)))');
  while (expr.includes('\\sqrt{')) {
    const idx = expr.indexOf('\\sqrt{');
    let pos = idx + 6;
    let depth = 1;
    let inner = '';
    while (pos < expr.length && depth > 0) {
      const ch = expr[pos];
      if (ch === '{') depth++;
      else if (ch === '}') {
        depth--;
        if (depth === 0) {
          pos++;
          break;
        }
      }
      if (depth > 0) inner += ch;
      pos++;
    }
    expr = expr.slice(0, idx) + `sqrt(${inner})` + expr.slice(pos);
  }
  return expr;
}

export function normalizeToJsExpr(raw: string): string {
  if (!raw) return '';
  let s = raw.trim();
  s = s.replace(/^\$+|\$+$/g, '').trim();
  s = s.replace(/\\left|\\right|\\\(|\\\)|\\\[|\\\]/g, '');
  const sup: Record<string, string> = {
    '⁰': '**0', '¹': '**1', '²': '**2', '³': '**3', '⁴': '**4',
    '⁵': '**5', '⁶': '**6', '⁷': '**7', '⁸': '**8', '⁹': '**9',
  };
  for (const [k, v] of Object.entries(sup)) s = s.split(k).join(v);
  s = s.replace(/[−–—]/g, '-').replace(/[×·]/g, '*').replace(/÷/g, '/');
  s = s.replace(/π/g, 'pi').replace(/θ/g, 'theta').replace(/∞/g, 'Infinity');
  s = s.replace(/√/g, 'sqrt');
  s = replaceLatexFrac(s);
  s = replaceLatexSqrt(s);
  s = s.replace(/\\cdot|\\times/g, '*').replace(/\\div/g, '/');
  s = s.replace(/\\pi/g, 'pi').replace(/\\theta/g, 'theta').replace(/\\infty/g, 'Infinity');
  s = s.replace(/\\(?:text|mathrm|mathbf)\{([^}]*)\}/g, '$1');
  s = s.replace(/\\[,;:! ]/g, ' ');

  for (const fn of ['cosec', 'sin', 'cos', 'tan', 'cot', 'sec', 'csc']) {
    s = s.replace(new RegExp(`\\\\?${fn}\\s*\\^(\\d+)\\s*\\(?([a-zA-Z0-9_]+)\\)?`, 'g'), `(${fn}($2)**$1)`);
    s = s.replace(new RegExp(`\\\\${fn}`, 'g'), fn);
  }
  s = s.replace(/(\d+(?:\.\d+)?)\s*(?:°|\^?\\circ|\s*deg\b)/g, '($1*pi/180)');
  s = s.replace(/\^\{([^}]+)\}/g, '**($1)');
  s = s.replace(/\^/g, '**');
  s = s.replace(/\{/g, '(').replace(/\}/g, ')');
  s = s.replace(/\b(?:cm|m|units?|radians?|rad|grades?|g)\b\.?$/i, '').trim();
  s = s.replace(/sqrt\s*(\d+|[a-zA-Z])/g, 'sqrt($1)');
  for (const fn of ['cosec', 'sin', 'cos', 'tan', 'cot', 'sec', 'csc']) {
    s = s.replace(new RegExp(`\\b${fn}\\s+(theta|[a-zA-Z])\\b`, 'g'), `${fn}($1)`);
  }

  // Insert implicit multiplication safely: 2x -> 2*x, 2(x+1) -> 2*(x+1), (x+2)(x+3) -> (x+2)*(x+3), x(x+1) -> x*(x+1)
  s = s.replace(/(\d)\s*([a-zA-Z(])/g, '$1*$2');
  s = s.replace(/\)\s*\(/g, ')*(');
  s = s.replace(/\)\s*([a-zA-Z0-9])/g, ')*$1');
  // Avoid inserting * after known function names like sin(x)
  s = s.replace(/\b([xyzkmnabcpqrt])\s*\(/g, '$1*(');
  // Restore double-asterisk if touched
  return s.trim();
}

function evalExpression(jsExpr: string, env: Record<string, number>): number | null {
  if (!jsExpr) return null;
  // Security allowlist check: only math identifiers, numbers, and operators
  const stripped = jsExpr.replace(/\b(?:sin|cos|tan|cot|sec|csc|cosec|sqrt|cbrt|abs|pi|Infinity|theta|[a-zA-Z])\b/g, '');
  if (/[^0-9+\-*/().,\s]/.test(stripped)) return null;

  try {
    const scope = {
      sin: Math.sin,
      cos: Math.cos,
      tan: Math.tan,
      cot: (v: number) => 1 / Math.tan(v),
      sec: (v: number) => 1 / Math.cos(v),
      csc: (v: number) => 1 / Math.sin(v),
      cosec: (v: number) => 1 / Math.sin(v),
      sqrt: Math.sqrt,
      cbrt: Math.cbrt,
      abs: Math.abs,
      pi: Math.PI,
      ...env,
    };
    const keys = Object.keys(scope);
    const vals = Object.values(scope);
    // eslint-disable-next-line no-new-func
    const fn = new Function(...keys, `"use strict"; return (${jsExpr});`);
    const out = fn(...vals);
    if (typeof out !== 'number' || Number.isNaN(out) || !Number.isFinite(out)) return null;
    return out;
  } catch {
    return null;
  }
}

function extractVariables(expr: string): string[] {
  const found = new Set<string>();
  for (const v of KNOWN_VARS) {
    if (new RegExp(`\\b${v}\\b`).test(expr)) found.add(v);
  }
  return Array.from(found);
}

function areExpressionsEquivalent(e1Raw: string, e2Raw: string, tol = 1e-5): boolean {
  const e1 = normalizeToJsExpr(e1Raw);
  const e2 = normalizeToJsExpr(e2Raw);
  if (!e1 || !e2) return false;
  if (e1 === e2) return true;

  const vars = Array.from(new Set([...extractVariables(e1), ...extractVariables(e2)]));
  if (vars.length === 0) {
    const v1 = evalExpression(e1, {});
    const v2 = evalExpression(e2, {});
    if (v1 === null || v2 === null) return false;
    return Math.abs(v1 - v2) <= tol * Math.max(1, Math.abs(v2));
  }

  const samples = [0.37, 0.71, 1.13, 1.89, 2.41, 3.17];
  let matched = 0;
  for (let i = 0; i < samples.length; i++) {
    const env: Record<string, number> = {};
    vars.forEach((v, idx) => {
      env[v] = samples[(i + idx) % samples.length];
    });
    const v1 = evalExpression(e1, env);
    const v2 = evalExpression(e2, env);
    if (v1 === null || v2 === null) continue;
    if (Math.abs(v1 - v2) > tol * Math.max(1, Math.abs(v2))) return false;
    matched++;
  }
  return matched >= 3;
}

function parseEquation(raw: string): [string, string] | null {
  if (!raw.includes('=') || raw.includes('<=') || raw.includes('>=') || raw.includes('!=')) return null;
  const parts = raw.split('=');
  if (parts.length !== 2) return null;
  return [parts[0].trim(), parts[1].trim()];
}

function parseMatrix(raw: string): string[][] | null {
  let s = raw.trim().replace(/^\$+|\$+$/g, '').trim();
  const latexMatch = s.match(/\\begin\{[pbvB]?matrix\}([\s\S]*?)\\end\{[pbvB]?matrix\}/);
  if (latexMatch) {
    const rows = latexMatch[1].split('\\\\').map((r) => r.trim()).filter(Boolean);
    return rows.map((r) => r.split('&').map((c) => c.trim()));
  }
  if (s.startsWith('[[') && s.endsWith(']]')) {
    const inner = s.slice(1, -1);
    const rowMatches = Array.from(inner.matchAll(/\[([^\]]+)\]/g));
    if (rowMatches.length > 0) {
      return rowMatches.map((m) => m[1].split(',').map((c) => c.trim()));
    }
  }
  return null;
}

function parseVector(raw: string): [string, string] | null {
  const s = raw.trim().replace(/^\$+|\$+$/g, '').trim();
  const mat = parseMatrix(s);
  if (mat && ((mat.length === 2 && mat[0].length === 1) || (mat.length === 1 && mat[0].length === 2))) {
    const flat = mat.flat();
    return [flat[0], flat[1]];
  }
  const pm = s.match(/^[(<[]\s*([^,]+)\s*,\s*([^,]+)\s*[)>\]]$/);
  if (pm) return [pm[1].trim(), pm[2].trim()];
  const ij = s.replace(/\\vec\{([ij])\}|\\hat\{([ij])\}/g, '$1$2');
  if (/[ij]/.test(ij)) {
    // Evaluate linear combination at i=1,j=0 and i=0,j=1
    const clean = normalizeToJsExpr(ij);
    const ci = evalExpression(clean.replace(/\bi\b/g, '1').replace(/\bj\b/g, '0'), {});
    const cj = evalExpression(clean.replace(/\bi\b/g, '0').replace(/\bj\b/g, '1'), {});
    if (ci !== null && cj !== null) return [String(ci), String(cj)];
  }
  return null;
}

function parseTupleOrAssignments(raw: string): Record<string, string> | string[] | null {
  const s = raw.trim().replace(/^\$+|\$+$/g, '').trim();
  if (s.includes('=') && (s.includes(',') || /\band\b/i.test(s) || s.includes(';'))) {
    const parts = s.split(/[,;]|\band\b/i);
    const out: Record<string, string> = {};
    for (const part of parts) {
      if (!part.includes('=')) return null;
      const [k, v] = part.split('=');
      out[k.trim().toLowerCase()] = v.trim();
    }
    return Object.keys(out).length ? out : null;
  }
  const pm = s.match(/^\(\s*(.+)\s*\)$/);
  if (pm && pm[1].includes(',')) {
    return pm[1].split(',').map((v) => v.trim());
  }
  return null;
}

export function verifyAnswerStatic(
  studentRaw: string,
  expectedRaw: string,
  verifierType = 'sympy_expr',
  acceptedEquivalents: string[] = []
): StaticVerifyResult {
  const studentClean = (studentRaw || '').trim();
  const expectedClean = (expectedRaw || '').trim();

  if (!studentClean) {
    return {
      is_equivalent: false,
      confidence: 'verified',
      verifier_used: `browser_${verifierType}`,
      student_normalized: '',
      expected_normalized: expectedClean,
      details: 'No answer provided.',
      error_category: 'Missing steps',
    };
  }

  const candidates = [expectedClean, ...acceptedEquivalents];

  if (verifierType === 'mcq') {
    const sLow = studentClean.toLowerCase().replace(/[. )]+$/g, '');
    for (const cand of candidates) {
      const cLow = cand.toLowerCase().replace(/[. )]+$/g, '');
      if (sLow === cLow || sLow.startsWith(`${cLow}.`) || cLow.startsWith(`${sLow}.`)) {
        return {
          is_equivalent: true,
          confidence: 'verified',
          verifier_used: 'browser_mcq',
          student_normalized: studentClean,
          expected_normalized: expectedClean,
          details: 'Selected the correct option.',
          error_category: '',
        };
      }
    }
    if (areExpressionsEquivalent(studentClean, expectedClean)) {
      return {
        is_equivalent: true,
        confidence: 'verified',
        verifier_used: 'browser_mcq_math',
        student_normalized: studentClean,
        expected_normalized: expectedClean,
        details: 'Answer matches the expected option mathematically.',
        error_category: '',
      };
    }
    return {
      is_equivalent: false,
      confidence: 'verified',
      verifier_used: 'browser_mcq',
      student_normalized: studentClean,
      expected_normalized: expectedClean,
      details: `Expected '${expectedClean}', received '${studentClean}'.`,
      error_category: 'Conceptual misunderstanding',
    };
  }

  if (verifierType === 'matrix') {
    const sMat = parseMatrix(studentClean);
    const eMat = parseMatrix(expectedClean);
    if (sMat && eMat) {
      if (sMat.length !== eMat.length || sMat[0].length !== eMat[0].length) {
        return {
          is_equivalent: false,
          confidence: 'verified',
          verifier_used: 'browser_matrix',
          student_normalized: JSON.stringify(sMat),
          expected_normalized: JSON.stringify(eMat),
          details: `Matrix order mismatch: got ${sMat.length}×${sMat[0].length}, expected ${eMat.length}×${eMat[0].length}.`,
          error_category: 'Conceptual misunderstanding',
        };
      }
      const ok = sMat.every((row, i) => row.every((cell, j) => areExpressionsEquivalent(cell, eMat[i][j])));
      return {
        is_equivalent: ok,
        confidence: 'verified',
        verifier_used: 'browser_matrix',
        student_normalized: JSON.stringify(sMat),
        expected_normalized: JSON.stringify(eMat),
        details: ok ? 'Matrix matches element-by-element.' : 'One or more matrix entries differ from the expected result.',
        error_category: ok ? '' : 'Arithmetic',
      };
    }
  }

  if (verifierType === 'vector') {
    const sVec = parseVector(studentClean);
    const eVec = parseVector(expectedClean);
    if (sVec && eVec) {
      const ok = areExpressionsEquivalent(sVec[0], eVec[0]) && areExpressionsEquivalent(sVec[1], eVec[1]);
      const flip = areExpressionsEquivalent(sVec[0], `-(${eVec[0]})`) && areExpressionsEquivalent(sVec[1], `-(${eVec[1]})`);
      return {
        is_equivalent: ok,
        confidence: 'verified',
        verifier_used: 'browser_vector',
        student_normalized: `(${sVec[0]}, ${sVec[1]})`,
        expected_normalized: `(${eVec[0]}, ${eVec[1]})`,
        details: ok ? 'Vector components match.' : flip ? 'Vector direction is reversed (opposite signs).' : 'Vector components do not match.',
        error_category: ok ? '' : flip ? 'Sign errors' : 'Calculation errors',
      };
    }
  }

  if (verifierType === 'tuple') {
    const sTup = parseTupleOrAssignments(studentClean);
    const eTup = parseTupleOrAssignments(expectedClean);
    if (sTup && eTup) {
      const sVals = Array.isArray(sTup) ? sTup : Object.values(sTup);
      const eVals = Array.isArray(eTup) ? eTup : Object.values(eTup);
      const ok =
        sVals.length === eVals.length &&
        (Array.isArray(sTup) || Array.isArray(eTup)
          ? sVals.every((v, idx) => areExpressionsEquivalent(v, eVals[idx]))
          : Object.keys(eTup).every((k) => k in sTup && areExpressionsEquivalent(sTup[k], eTup[k])));
      return {
        is_equivalent: ok,
        confidence: 'verified',
        verifier_used: 'browser_tuple',
        student_normalized: studentClean,
        expected_normalized: expectedClean,
        details: ok ? 'All ordered pair / variable values match.' : 'Ordered pair / variable values do not match.',
        error_category: ok ? '' : 'Algebraic manipulation',
      };
    }
  }

  if (verifierType === 'equation' || (expectedClean.includes('=') && studentClean.includes('='))) {
    const sEq = parseEquation(studentClean);
    const eEq = parseEquation(expectedClean);
    if (sEq && eEq) {
      const fs = `(${normalizeToJsExpr(sEq[0])})-(${normalizeToJsExpr(sEq[1])})`;
      const fe = `(${normalizeToJsExpr(eEq[0])})-(${normalizeToJsExpr(eEq[1])})`;
      const vars = Array.from(new Set([...extractVariables(fs), ...extractVariables(fe)]));
      const pts = [0.41, 1.23, 2.37, -0.83, 3.11];
      let ratio: number | null = null;
      let consistent = true;
      let matched = 0;
      for (let i = 0; i < pts.length; i++) {
        const env: Record<string, number> = {};
        vars.forEach((v, idx) => {
          env[v] = pts[(i + idx) % pts.length];
        });
        const vs = evalExpression(fs, env);
        const ve = evalExpression(fe, env);
        if (vs === null || ve === null || Math.abs(ve) < 1e-7) continue;
        const r = vs / ve;
        if (ratio === null) ratio = r;
        else if (Math.abs(r - ratio) > 1e-4 * Math.max(1, Math.abs(ratio))) {
          consistent = false;
          break;
        }
        matched++;
      }
      if (consistent && matched >= 3 && ratio !== null && Math.abs(ratio) > 1e-7) {
        return {
          is_equivalent: true,
          confidence: 'verified',
          verifier_used: 'browser_equation',
          student_normalized: studentClean,
          expected_normalized: expectedClean,
          details: 'Equations represent the exact same mathematical relationship.',
          error_category: '',
        };
      }
      return {
        is_equivalent: false,
        confidence: 'verified',
        verifier_used: 'browser_equation',
        student_normalized: studentClean,
        expected_normalized: expectedClean,
        details: 'The equations are not mathematically equivalent.',
        error_category: 'Algebraic manipulation',
      };
    }
  }

  // Strip optional "x =" prefix if expected is a pure value
  let sExpr = studentClean;
  if (sExpr.includes('=') && !expectedClean.includes('=')) {
    const [lhs, rhs] = sExpr.split('=');
    if (/^[a-zA-Z][a-zA-Z0-9_()]*$/.test(lhs.trim())) sExpr = rhs.trim();
  }

  for (const cand of candidates) {
    let cExpr = cand;
    if (cExpr.includes('=') && !sExpr.includes('=')) {
      const [lhs, rhs] = cExpr.split('=');
      if (/^[a-zA-Z][a-zA-Z0-9_()]*$/.test(lhs.trim())) cExpr = rhs.trim();
    }
    if (areExpressionsEquivalent(sExpr, cExpr)) {
      return {
        is_equivalent: true,
        confidence: 'verified',
        verifier_used: 'browser_symbolic_numeric',
        student_normalized: normalizeToJsExpr(sExpr),
        expected_normalized: normalizeToJsExpr(cExpr),
        details: 'Mathematically equivalent expression verified.',
        error_category: '',
      };
    }
    if (areExpressionsEquivalent(sExpr, `-(${cExpr})`) && !areExpressionsEquivalent(cExpr, '0')) {
      return {
        is_equivalent: false,
        confidence: 'verified',
        verifier_used: 'browser_symbolic_numeric',
        student_normalized: normalizeToJsExpr(sExpr),
        expected_normalized: normalizeToJsExpr(cExpr),
        details: 'Sign error detected: your result is the exact negative of the expected answer.',
        error_category: 'Sign errors',
      };
    }
  }

  const compact = (t: string) => t.toLowerCase().replace(/\s+/g, '');
  if (candidates.some((c) => compact(c) === compact(studentClean))) {
    return {
      is_equivalent: true,
      confidence: 'verified',
      verifier_used: 'browser_text',
      student_normalized: studentClean,
      expected_normalized: expectedClean,
      details: 'Matches expected answer.',
      error_category: '',
    };
  }

  return {
    is_equivalent: false,
    confidence: 'verified',
    verifier_used: 'browser_symbolic_numeric',
    student_normalized: normalizeToJsExpr(sExpr) || studentClean,
    expected_normalized: expectedClean,
    details: `Your expression '${studentClean}' is not mathematically equivalent to '${expectedClean}'.`,
    error_category: 'Calculation errors',
  };
}

export function verifyStepTransitionStatic(prevRaw: string, currRaw: string): {
  valid: boolean | null;
  confidence: string;
  error_category?: string;
  reason: string;
} {
  const prev = (prevRaw || '').trim();
  const curr = (currRaw || '').trim();
  if (!prev || !curr) return { valid: null, confidence: 'uncertain', reason: 'Insufficient expressions.' };

  if (prev.includes('=') && curr.includes('=')) {
    const res = verifyAnswerStatic(curr, prev, 'equation');
    if (res.is_equivalent) return { valid: true, confidence: 'verified', reason: 'Valid equivalent equation transformation.' };
    return {
      valid: false,
      confidence: 'verified',
      error_category: 'Algebraic manipulation',
      reason: `Equation changed meaning from \`${prev}\` to \`${curr}\`. Check sign changes when moving terms across '='.`,
    };
  }

  if (areExpressionsEquivalent(prev, curr)) {
    return { valid: true, confidence: 'verified', reason: 'Algebraically equivalent step.' };
  }
  if (areExpressionsEquivalent(prev, `-(${curr})`)) {
    return {
      valid: false,
      confidence: 'verified',
      error_category: 'Sign errors',
      reason: `Sign error: \`${curr}\` is the negative of \`${prev}\`.`,
    };
  }

  const pNorm = normalizeToJsExpr(prev);
  const cNorm = normalizeToJsExpr(curr);
  if (pNorm && cNorm && evalExpression(pNorm, { x: 1.5, y: 2.1, theta: 0.7 }) !== null && evalExpression(cNorm, { x: 1.5, y: 2.1, theta: 0.7 }) !== null) {
    return {
      valid: false,
      confidence: 'verified',
      error_category: 'Algebraic manipulation',
      reason: `Step \`${curr}\` is not mathematically equivalent to previous step \`${prev}\`.`,
    };
  }

  return { valid: null, confidence: 'uncertain', reason: 'Step contains prose or notation not directly comparable.' };
}
