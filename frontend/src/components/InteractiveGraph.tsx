import React from 'react';

interface InteractiveGraphProps {
  config: Record<string, any>;
}

/**
 * Crisp mathematical SVG visualizer supporting Grade 9 lesson diagrams:
 * linear_inequality, polynomial_roots, coordinate_line, transformation, vector_plot, box_plot, limit_graph.
 */
export const InteractiveGraph: React.FC<InteractiveGraphProps> = ({ config }) => {
  const width = 520;
  const height = 280;
  const pad = 36;

  if (config.type === 'box_plot') {
    const min = Number(config.min ?? 10);
    const q1 = Number(config.q1 ?? 15);
    const med = Number(config.median ?? 20);
    const q3 = Number(config.q3 ?? 23);
    const max = Number(config.max ?? 26);
    const domainMin = min - 2;
    const domainMax = max + 2;
    const sx = (v: number) => pad + ((v - domainMin) / (domainMax - domainMin)) * (width - 2 * pad);
    const midY = 125;

    return (
      <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4">
        <p className="text-xs font-semibold text-[var(--text-secondary)] mb-2">{config.title}</p>
        <svg viewBox={`0 0 ${width} ${height - 60}`} className="w-full h-auto max-h-56">
          <line x1={pad} y1={175} x2={width - pad} y2={175} stroke="var(--border-strong)" strokeWidth={1.5} />
          {[min, q1, med, q3, max].map((v) => (
            <g key={v}>
              <line x1={sx(v)} y1={170} x2={sx(v)} y2={180} stroke="var(--text-muted)" strokeWidth={1.5} />
              <text x={sx(v)} y={196} textAnchor="middle" fontSize={11} fill="var(--text-secondary)">
                {v}
              </text>
            </g>
          ))}
          {/* Whiskers */}
          <line x1={sx(min)} y1={midY} x2={sx(q1)} y2={midY} stroke="#0f766e" strokeWidth={2.5} />
          <line x1={sx(q3)} y1={midY} x2={sx(max)} y2={midY} stroke="#0f766e" strokeWidth={2.5} />
          <line x1={sx(min)} y1={midY - 18} x2={sx(min)} y2={midY + 18} stroke="#0f766e" strokeWidth={2.5} />
          <line x1={sx(max)} y1={midY - 18} x2={sx(max)} y2={midY + 18} stroke="#0f766e" strokeWidth={2.5} />
          {/* Box */}
          <rect
            x={sx(q1)}
            y={midY - 26}
            width={sx(q3) - sx(q1)}
            height={52}
            fill="rgba(15, 118, 110, 0.16)"
            stroke="#0f766e"
            strokeWidth={2.5}
            rx={4}
          />
          <line x1={sx(med)} y1={midY - 26} x2={sx(med)} y2={midY + 26} stroke="#c2410c" strokeWidth={3} />
          {/* Labels */}
          <text x={sx(min)} y={midY - 26} textAnchor="middle" fontSize={10} fill="var(--text-muted)">Min</text>
          <text x={sx(q1)} y={midY - 34} textAnchor="middle" fontSize={10} fontWeight="600" fill="#0f766e">Q₁={q1}</text>
          <text x={sx(med)} y={midY - 34} textAnchor="middle" fontSize={10} fontWeight="600" fill="#c2410c">Med={med}</text>
          <text x={sx(q3)} y={midY - 34} textAnchor="middle" fontSize={10} fontWeight="600" fill="#0f766e">Q₃={q3}</text>
          <text x={sx(max)} y={midY - 26} textAnchor="middle" fontSize={10} fill="var(--text-muted)">Max</text>
        </svg>
      </div>
    );
  }

  // Coordinate-plane graphs
  const xMin = config.type === 'transformation' ? -2 : -6;
  const xMax = config.type === 'transformation' ? 13 : 8;
  const yMin = config.type === 'transformation' ? -3 : -5;
  const yMax = config.type === 'transformation' ? 8 : 8;

  const toX = (x: number) => pad + ((x - xMin) / (xMax - xMin)) * (width - 2 * pad);
  const toY = (y: number) => height - pad - ((y - yMin) / (yMax - yMin)) * (height - 2 * pad);

  const gridLines = [];
  for (let gx = Math.ceil(xMin); gx <= Math.floor(xMax); gx++) {
    gridLines.push(
      <line key={`gx-${gx}`} x1={toX(gx)} y1={pad} x2={toX(gx)} y2={height - pad} stroke="var(--border-subtle)" strokeWidth={gx === 0 ? 1.8 : 0.7} />
    );
  }
  for (let gy = Math.ceil(yMin); gy <= Math.floor(yMax); gy++) {
    gridLines.push(
      <line key={`gy-${gy}`} x1={pad} y1={toY(gy)} x2={width - pad} y2={toY(gy)} stroke="var(--border-subtle)" strokeWidth={gy === 0 ? 1.8 : 0.7} />
    );
  }

  return (
    <div className="rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] p-4">
      <p className="text-xs font-semibold text-[var(--text-secondary)] mb-2">{config.title}</p>
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto max-h-72">
        {gridLines}
        {/* Axes */}
        <line x1={pad} y1={toY(0)} x2={width - pad} y2={toY(0)} stroke="var(--text-secondary)" strokeWidth={1.6} />
        <line x1={toX(0)} y1={pad} x2={toX(0)} y2={height - pad} stroke="var(--text-secondary)" strokeWidth={1.6} />
        <text x={width - pad + 8} y={toY(0) + 4} fontSize={11} fill="var(--text-muted)">X</text>
        <text x={toX(0) - 4} y={pad - 8} fontSize={11} fill="var(--text-muted)">Y</text>

        {config.type === 'linear_inequality' && (
          <>
            <rect
              x={toX(-1.5)}
              y={pad}
              width={toX(xMax) - toX(-1.5)}
              height={height - 2 * pad}
              fill="rgba(15, 118, 110, 0.12)"
            />
            <line
              x1={toX(-1.5)}
              y1={pad}
              x2={toX(-1.5)}
              y2={height - pad}
              stroke="#c2410c"
              strokeWidth={2}
              strokeDasharray="6 4"
            />
            <line
              x1={toX(-3.5)}
              y1={toY(2 * -3.5 + 3)}
              x2={toX(2.5)}
              y2={toY(2 * 2.5 + 3)}
              stroke="#0f766e"
              strokeWidth={2.5}
            />
            {(config.points || []).map(([px, py]: [number, number], idx: number) => (
              <g key={idx}>
                <circle cx={toX(px)} cy={toY(py)} r={4.5} fill="#0f766e" />
                <text x={toX(px) + 7} y={toY(py) - 6} fontSize={10} fill="var(--text-primary)">({px},{py})</text>
              </g>
            ))}
          </>
        )}

        {config.type === 'polynomial_roots' && (() => {
          const pts: string[] = [];
          for (let xv = -3.2; xv <= 4.2; xv += 0.15) {
            const yv = xv * xv - xv - 6;
            if (yv >= yMin && yv <= yMax) {
              pts.push(`${toX(xv)},${toY(yv)}`);
            }
          }
          return (
            <>
              <polyline fill="none" stroke="#0f766e" strokeWidth={2.5} points={pts.join(' ')} />
              {(config.roots || []).map((r: number) => (
                <g key={r}>
                  <circle cx={toX(r)} cy={toY(0)} r={5} fill="#c2410c" />
                  <text x={toX(r)} y={toY(0) - 10} textAnchor="middle" fontSize={10} fontWeight="600" fill="#c2410c">
                    root x={r}
                  </text>
                </g>
              ))}
            </>
          );
        })()}

        {config.type === 'coordinate_line' && (
          <>
            <line
              x1={toX(-6)}
              y1={toY((-config.c - config.a * -6) / config.b)}
              x2={toX(7)}
              y2={toY((-config.c - config.a * 7) / config.b)}
              stroke="#0f766e"
              strokeWidth={2.5}
            />
            {(config.points || []).map(([px, py]: [number, number], idx: number) => (
              <g key={idx}>
                <circle cx={toX(px)} cy={toY(py)} r={4.5} fill="#c2410c" />
                <text x={toX(px) + 6} y={toY(py) - 6} fontSize={10} fill="var(--text-primary)">({px}, {py})</text>
              </g>
            ))}
          </>
        )}

        {config.type === 'transformation' && (
          <>
            <polygon
              points={(config.object || []).map(([x, y]: [number, number]) => `${toX(x)},${toY(y)}`).join(' ')}
              fill="rgba(15, 118, 110, 0.2)"
              stroke="#0f766e"
              strokeWidth={2.2}
            />
            <polygon
              points={(config.image || []).map(([x, y]: [number, number]) => `${toX(x)},${toY(y)}`).join(' ')}
              fill="rgba(194, 65, 12, 0.2)"
              stroke="#c2410c"
              strokeWidth={2.2}
            />
            <text x={toX(3.5)} y={toY(6.5)} fontSize={11} fontWeight="600" fill="#0f766e">Object ΔABC</text>
            <text x={toX(8.5)} y={toY(3.6)} fontSize={11} fontWeight="600" fill="#c2410c">Image ΔA'B'C'</text>
          </>
        )}

        {config.type === 'vector_plot' && (
          <>
            {(config.vectors || []).map((v: any, idx: number) => (
              <g key={idx}>
                <line
                  x1={toX(v.from[0])}
                  y1={toY(v.from[1])}
                  x2={toX(v.to[0])}
                  y2={toY(v.to[1])}
                  stroke={v.color}
                  strokeWidth={3}
                />
                <circle cx={toX(v.to[0])} cy={toY(v.to[1])} r={4.5} fill={v.color} />
                <text x={toX(v.to[0]) + 8} y={toY(v.to[1]) + (idx * 14)} fontSize={11} fontWeight="600" fill={v.color}>
                  {v.label}
                </text>
              </g>
            ))}
          </>
        )}

        {config.type === 'limit_graph' && (
          <>
            <line x1={toX(-4)} y1={toY(1)} x2={toX(2)} y2={toY(3)} stroke="#0f766e" strokeWidth={2.5} />
            <circle cx={toX(2)} cy={toY(3)} r={5} fill="var(--bg-surface)" stroke="#0f766e" strokeWidth={2.5} />
            <line x1={toX(2)} y1={toY(5)} x2={toX(6)} y2={toY(6.5)} stroke="#c2410c" strokeWidth={2.5} />
            <circle cx={toX(2)} cy={toY(5)} r={5} fill="#c2410c" />
            <line x1={toX(2)} y1={pad} x2={toX(2)} y2={height - pad} stroke="var(--text-muted)" strokeDasharray="4 4" />
            <text x={toX(2) - 52} y={toY(3) - 8} fontSize={10} fontWeight="600" fill="#0f766e">LHL = 3</text>
            <text x={toX(2) + 8} y={toY(5) - 8} fontSize={10} fontWeight="600" fill="#c2410c">RHL = 5</text>
          </>
        )}
      </svg>
    </div>
  );
};
