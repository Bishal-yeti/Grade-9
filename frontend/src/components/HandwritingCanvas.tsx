import React, { useEffect, useRef, useState } from 'react';
import { Stage, Layer, Line, Rect, Text, Arrow, Group, Transformer } from 'react-konva';
import type Konva from 'konva';
import {
  Pen,
  Eraser,
  Undo2,
  Redo2,
  ZoomIn,
  ZoomOut,
  Hand,
  SquareDashedMousePointer,
  MousePointer2,
  Plus,
  Trash2,
  ImageDown,
  FileDown,
  Type,
  Grid3X3,
} from 'lucide-react';
import type { CanvasObject, CanvasPage, CanvasStroke, CorrectionAnnotation } from '../types';

interface HandwritingCanvasProps {
  pages: CanvasPage[];
  annotations: CorrectionAnnotation[];
  onChangePages: (pages: CanvasPage[]) => void;
  onExportPdf?: () => void;
}

const PEN_COLORS = [
  { name: 'Slate Ink', hex: '#0f172a' },
  { name: 'Alpine Teal', hex: '#0f766e' },
  { name: 'Cobalt', hex: '#1d4ed8' },
  { name: 'Terracotta', hex: '#c2410c' },
  { name: 'Forest', hex: '#15803d' },
];

const PEN_SIZES = [2, 3.5, 6, 9];

type ToolMode = 'pen' | 'eraser' | 'select' | 'clear_area' | 'pan' | 'text';

export const HandwritingCanvas: React.FC<HandwritingCanvasProps> = ({
  pages,
  annotations,
  onChangePages,
  onExportPdf,
}) => {
  const safePages: CanvasPage[] =
    pages && pages.length > 0
      ? pages
      : [{ page_id: 'page-1', name: 'Page 1', paper_style: 'grid', strokes: [], objects: [] }];

  const [activeIdx, setActiveIdx] = useState(0);
  const currentPage = safePages[Math.min(activeIdx, safePages.length - 1)];

  const [tool, setTool] = useState<ToolMode>('pen');
  const [penColor, setPenColor] = useState('#0f172a');
  const [strokeWidth, setStrokeWidth] = useState(3.5);
  const [scale, setScale] = useState(1);
  const [stagePos, setStagePos] = useState({ x: 0, y: 0 });
  const [selectedObjId, setSelectedObjId] = useState<string | null>(null);
  const [clearBox, setClearBox] = useState<{ x: number; y: number; w: number; h: number } | null>(null);
  const [showAnnotations, setShowAnnotations] = useState(true);

  // Per-page undo / redo stacks
  const [history, setHistory] = useState<Record<string, { past: CanvasPage[]; future: CanvasPage[] }>>({});

  const isDrawing = useRef(false);
  const stageRef = useRef<Konva.Stage | null>(null);
  const trRef = useRef<Konva.Transformer | null>(null);
  const objRefs = useRef<Record<string, Konva.Node | null>>({});

  const canvasW = 860;
  const canvasH = 520;

  useEffect(() => {
    if (trRef.current) {
      const node = selectedObjId ? objRefs.current[selectedObjId] : null;
      trRef.current.nodes(node ? [node] : []);
      trRef.current.getLayer()?.batchDraw();
    }
  }, [selectedObjId, currentPage.objects]);

  const commitPageUpdate = (updatedPage: CanvasPage, recordHistory = true) => {
    const pid = currentPage.page_id;
    if (recordHistory) {
      setHistory((prev) => {
        const entry = prev[pid] || { past: [], future: [] };
        return {
          ...prev,
          [pid]: {
            past: [...entry.past.slice(-30), JSON.parse(JSON.stringify(currentPage))],
            future: [],
          },
        };
      });
    }
    const nextPages = safePages.map((p, idx) => (idx === Math.min(activeIdx, safePages.length - 1) ? updatedPage : p));
    onChangePages(nextPages);
  };

  const handleUndo = () => {
    const pid = currentPage.page_id;
    const entry = history[pid];
    if (!entry || entry.past.length === 0) return;
    const previous = entry.past[entry.past.length - 1];
    setHistory((prev) => ({
      ...prev,
      [pid]: {
        past: entry.past.slice(0, -1),
        future: [JSON.parse(JSON.stringify(currentPage)), ...entry.future],
      },
    }));
    const nextPages = safePages.map((p) => (p.page_id === pid ? previous : p));
    onChangePages(nextPages);
  };

  const handleRedo = () => {
    const pid = currentPage.page_id;
    const entry = history[pid];
    if (!entry || entry.future.length === 0) return;
    const nextState = entry.future[0];
    setHistory((prev) => ({
      ...prev,
      [pid]: {
        past: [...entry.past, JSON.parse(JSON.stringify(currentPage))],
        future: entry.future.slice(1),
      },
    }));
    const nextPages = safePages.map((p) => (p.page_id === pid ? nextState : p));
    onChangePages(nextPages);
  };

  const getPointerOnCanvas = () => {
    const stage = stageRef.current;
    if (!stage) return null;
    const ptr = stage.getPointerPosition();
    if (!ptr) return null;
    return {
      x: (ptr.x - stagePos.x) / scale,
      y: (ptr.y - stagePos.y) / scale,
    };
  };

  const handlePointerDown = (e: Konva.KonvaEventObject<MouseEvent | TouchEvent>) => {
    if (tool === 'pan') return;
    if (tool === 'select') {
      if (e.target === e.target.getStage()) {
        setSelectedObjId(null);
      }
      return;
    }

    const pos = getPointerOnCanvas();
    if (!pos) return;

    if (tool === 'text') {
      const label = window.prompt('Enter mathematical text or expression to place on canvas:');
      if (label && label.trim()) {
        const newObj: CanvasObject = {
          id: `obj-${Date.now()}`,
          type: 'text',
          x: pos.x,
          y: pos.y,
          text: label.trim(),
          color: penColor,
          fontSize: 18,
        };
        commitPageUpdate({ ...currentPage, objects: [...currentPage.objects, newObj] });
        setTool('select');
        setSelectedObjId(newObj.id);
      }
      return;
    }

    if (tool === 'clear_area') {
      isDrawing.current = true;
      setClearBox({ x: pos.x, y: pos.y, w: 0, h: 0 });
      return;
    }

    isDrawing.current = true;
    const newStroke: CanvasStroke = {
      id: `st-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      tool: tool === 'eraser' ? 'eraser' : 'pen',
      color: tool === 'eraser' ? '#ffffff' : penColor,
      strokeWidth: tool === 'eraser' ? strokeWidth * 4 : strokeWidth,
      points: [pos.x, pos.y],
    };
    commitPageUpdate({ ...currentPage, strokes: [...currentPage.strokes, newStroke] }, true);
  };

  const handlePointerMove = () => {
    if (!isDrawing.current) return;
    const pos = getPointerOnCanvas();
    if (!pos) return;

    if (tool === 'clear_area' && clearBox) {
      setClearBox({ ...clearBox, w: pos.x - clearBox.x, h: pos.y - clearBox.y });
      return;
    }

    if (tool === 'pen' || tool === 'eraser') {
      const strokes = [...currentPage.strokes];
      if (strokes.length === 0) return;
      const last = { ...strokes[strokes.length - 1] };
      last.points = [...last.points, pos.x, pos.y];
      strokes[strokes.length - 1] = last;
      commitPageUpdate({ ...currentPage, strokes }, false);
    }
  };

  const handlePointerUp = () => {
    if (!isDrawing.current) return;
    isDrawing.current = false;

    if (tool === 'clear_area' && clearBox) {
      const x1 = Math.min(clearBox.x, clearBox.x + clearBox.w);
      const x2 = Math.max(clearBox.x, clearBox.x + clearBox.w);
      const y1 = Math.min(clearBox.y, clearBox.y + clearBox.h);
      const y2 = Math.max(clearBox.y, clearBox.y + clearBox.h);
      if (Math.abs(x2 - x1) > 6 && Math.abs(y2 - y1) > 6) {
        const filteredStrokes = currentPage.strokes.filter((s) => {
          for (let i = 0; i < s.points.length - 1; i += 2) {
            const px = s.points[i];
            const py = s.points[i + 1];
            if (px >= x1 && px <= x2 && py >= y1 && py <= y2) {
              return false;
            }
          }
          return true;
        });
        const filteredObjs = currentPage.objects.filter(
          (o) => !(o.x >= x1 && o.x <= x2 && o.y >= y1 && o.y <= y2)
        );
        commitPageUpdate({ ...currentPage, strokes: filteredStrokes, objects: filteredObjs }, true);
      }
      setClearBox(null);
    }
  };

  const addPage = () => {
    const newPage: CanvasPage = {
      page_id: `page-${safePages.length + 1}-${Date.now().toString(36).slice(-3)}`,
      name: `Page ${safePages.length + 1}`,
      paper_style: currentPage.paper_style,
      strokes: [],
      objects: [],
    };
    onChangePages([...safePages, newPage]);
    setActiveIdx(safePages.length);
  };

  const deleteCurrentPage = () => {
    if (safePages.length <= 1) {
      commitPageUpdate({ ...currentPage, strokes: [], objects: [] });
      return;
    }
    const next = safePages.filter((_, idx) => idx !== activeIdx);
    onChangePages(next);
    setActiveIdx(Math.max(0, activeIdx - 1));
  };

  const cyclePaperStyle = () => {
    const order: Array<'grid' | 'ruled' | 'blank'> = ['grid', 'ruled', 'blank'];
    const nextStyle = order[(order.indexOf(currentPage.paper_style) + 1) % order.length];
    commitPageUpdate({ ...currentPage, paper_style: nextStyle }, false);
  };

  const exportPng = () => {
    if (!stageRef.current) return;
    const dataUrl = stageRef.current.toDataURL({ pixelRatio: 2 });
    const a = document.createElement('a');
    a.href = dataUrl;
    a.download = `yeti-math-${currentPage.name.toLowerCase().replace(/\s+/g, '-')}.png`;
    a.click();
  };

  const pidHistory = history[currentPage.page_id] || { past: [], future: [] };
  const pageAnnotations = annotations.filter(
    (a) => a.bbox && (a.target_id === currentPage.page_id || a.target_type === 'step')
  );

  // Paper background lines
  const paperLines: React.ReactNode[] = [];
  if (currentPage.paper_style === 'grid') {
    for (let x = 25; x < canvasW; x += 25) {
      paperLines.push(<Line key={`gv-${x}`} points={[x, 0, x, canvasH]} stroke="#e2e8f0" strokeWidth={0.8} listening={false} />);
    }
    for (let y = 25; y < canvasH; y += 25) {
      paperLines.push(<Line key={`gh-${y}`} points={[0, y, canvasW, y]} stroke="#e2e8f0" strokeWidth={0.8} listening={false} />);
    }
  } else if (currentPage.paper_style === 'ruled') {
    for (let y = 32; y < canvasH; y += 28) {
      paperLines.push(<Line key={`rh-${y}`} points={[0, y, canvasW, y]} stroke="#dbeafe" strokeWidth={1} listening={false} />);
    }
    paperLines.push(<Line key="margin" points={[56, 0, 56, canvasH]} stroke="#fca5a5" strokeWidth={1.2} listening={false} />);
  }

  return (
    <div className="space-y-2.5" data-testid="handwriting-canvas-wrapper">
      {/* Toolbar */}
      <div className="flex flex-wrap items-center gap-1.5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-subtle)] p-2">
        <div className="flex items-center gap-1 border-r border-[var(--border-subtle)] pr-2">
          {([
            { id: 'pen', icon: Pen, label: 'Freehand Pen' },
            { id: 'eraser', icon: Eraser, label: 'Eraser' },
            { id: 'clear_area', icon: SquareDashedMousePointer, label: 'Clear Area' },
            { id: 'select', icon: MousePointer2, label: 'Move & Resize Objects' },
            { id: 'text', icon: Type, label: 'Place Equation Text' },
            { id: 'pan', icon: Hand, label: 'Pan Canvas' },
          ] as const).map((t) => {
            const Icon = t.icon;
            return (
              <button
                key={t.id}
                type="button"
                title={t.label}
                aria-label={t.label}
                onClick={() => setTool(t.id)}
                className={`p-2 rounded-lg text-xs transition-colors ${
                  tool === t.id
                    ? 'bg-[var(--accent-primary)] text-white dark:text-[#06211e]'
                    : 'bg-[var(--bg-surface)] text-[var(--text-secondary)] hover:text-[var(--text-primary)]'
                }`}
              >
                <Icon className="w-4 h-4" />
              </button>
            );
          })}
        </div>

        {/* Colors */}
        <div className="flex items-center gap-1 border-r border-[var(--border-subtle)] pr-2">
          {PEN_COLORS.map((c) => (
            <button
              key={c.hex}
              type="button"
              title={c.name}
              aria-label={`Color ${c.name}`}
              onClick={() => {
                setPenColor(c.hex);
                if (tool === 'eraser') setTool('pen');
              }}
              className={`w-6 h-6 rounded-full border-2 transition-transform ${
                penColor === c.hex ? 'scale-110 border-[var(--text-primary)]' : 'border-transparent'
              }`}
              style={{ backgroundColor: c.hex }}
            />
          ))}
        </div>

        {/* Thickness */}
        <div className="flex items-center gap-1 border-r border-[var(--border-subtle)] pr-2">
          {PEN_SIZES.map((sz) => (
            <button
              key={sz}
              type="button"
              title={`Thickness ${sz}px`}
              aria-label={`Pen thickness ${sz}`}
              onClick={() => setStrokeWidth(sz)}
              className={`w-7 h-7 rounded-lg flex items-center justify-center ${
                strokeWidth === sz ? 'bg-[var(--accent-soft)] border border-[var(--accent-primary)]' : 'bg-[var(--bg-surface)]'
              }`}
            >
              <span className="rounded-full bg-[var(--text-primary)]" style={{ width: sz + 3, height: sz + 3 }} />
            </button>
          ))}
        </div>

        {/* Undo / Redo / Zoom */}
        <div className="flex items-center gap-1 border-r border-[var(--border-subtle)] pr-2">
          <button type="button" onClick={handleUndo} disabled={pidHistory.past.length === 0} title="Undo" aria-label="Undo" className="p-2 rounded-lg bg-[var(--bg-surface)] disabled:opacity-35">
            <Undo2 className="w-4 h-4" />
          </button>
          <button type="button" onClick={handleRedo} disabled={pidHistory.future.length === 0} title="Redo" aria-label="Redo" className="p-2 rounded-lg bg-[var(--bg-surface)] disabled:opacity-35">
            <Redo2 className="w-4 h-4" />
          </button>
          <button type="button" onClick={() => setScale((s) => Math.min(2.2, +(s + 0.15).toFixed(2)))} title="Zoom In" aria-label="Zoom In" className="p-2 rounded-lg bg-[var(--bg-surface)]">
            <ZoomIn className="w-4 h-4" />
          </button>
          <button type="button" onClick={() => setScale((s) => Math.max(0.55, +(s - 0.15).toFixed(2)))} title="Zoom Out" aria-label="Zoom Out" className="p-2 rounded-lg bg-[var(--bg-surface)]">
            <ZoomOut className="w-4 h-4" />
          </button>
          <span className="text-[11px] font-mono px-1 text-[var(--text-muted)]">{Math.round(scale * 100)}%</span>
        </div>

        {/* Paper, Annotations & Export */}
        <div className="flex items-center gap-1 ml-auto">
          <button type="button" onClick={cyclePaperStyle} className="yeti-btn-secondary px-2 py-1.5 text-xs flex items-center gap-1" title="Switch Paper Style">
            <Grid3X3 className="w-3.5 h-3.5" />
            {currentPage.paper_style}
          </button>
          {annotations.length > 0 && (
            <button
              type="button"
              onClick={() => setShowAnnotations((v) => !v)}
              className={`px-2 py-1.5 text-xs rounded-lg border font-medium ${
                showAnnotations ? 'border-[var(--accent-warm)] text-[var(--accent-warm)] bg-[var(--accent-warm-soft)]' : 'yeti-btn-secondary'
              }`}
            >
              AI Markup {showAnnotations ? 'On' : 'Off'}
            </button>
          )}
          <button type="button" onClick={exportPng} className="yeti-btn-secondary px-2 py-1.5 text-xs flex items-center gap-1" title="Export Canvas Image (PNG)">
            <ImageDown className="w-3.5 h-3.5" /> PNG
          </button>
          {onExportPdf && (
            <button type="button" onClick={onExportPdf} className="yeti-btn-secondary px-2 py-1.5 text-xs flex items-center gap-1" title="Download PDF">
              <FileDown className="w-3.5 h-3.5" /> PDF
            </button>
          )}
        </div>
      </div>

      {/* Interactive Konva Stage */}
      <div
        className="overflow-auto rounded-xl border border-[var(--border-strong)] bg-white shadow-inner touch-none"
        style={{ maxHeight: 540 }}
        data-testid="konva-canvas-container"
      >
        <Stage
          ref={stageRef}
          width={canvasW}
          height={canvasH}
          scaleX={scale}
          scaleY={scale}
          x={stagePos.x}
          y={stagePos.y}
          draggable={tool === 'pan'}
          onDragEnd={(e) => {
            if (tool === 'pan') setStagePos({ x: e.target.x(), y: e.target.y() });
          }}
          onMouseDown={handlePointerDown}
          onMouseMove={handlePointerMove}
          onMouseUp={handlePointerUp}
          onTouchStart={handlePointerDown}
          onTouchMove={handlePointerMove}
          onTouchEnd={handlePointerUp}
        >
          <Layer>
            <Rect x={0} y={0} width={canvasW} height={canvasH} fill="#ffffff" listening={false} />
            {paperLines}

            {/* Freehand Strokes */}
            {currentPage.strokes.map((st) => (
              <Line
                key={st.id}
                points={st.points}
                stroke={st.color}
                strokeWidth={st.strokeWidth}
                tension={0.45}
                lineCap="round"
                lineJoin="round"
                globalCompositeOperation={st.tool === 'eraser' ? 'destination-out' : 'source-over'}
                listening={false}
              />
            ))}

            {/* Movable & Resizable Text / Math Objects */}
            {currentPage.objects.map((obj) => (
              <Text
                key={obj.id}
                ref={(node) => {
                  objRefs.current[obj.id] = node;
                }}
                x={obj.x}
                y={obj.y}
                text={obj.text || ''}
                fontSize={obj.fontSize || 18}
                fontFamily="IBM Plex Mono, monospace"
                fill={obj.color}
                draggable={tool === 'select'}
                onClick={() => tool === 'select' && setSelectedObjId(obj.id)}
                onDragEnd={(e) => {
                  const nextObjs = currentPage.objects.map((o) =>
                    o.id === obj.id ? { ...o, x: e.target.x(), y: e.target.y() } : o
                  );
                  commitPageUpdate({ ...currentPage, objects: nextObjs }, true);
                }}
                onTransformEnd={(e) => {
                  const node = e.target;
                  const scaleX = node.scaleX();
                  node.scaleX(1);
                  node.scaleY(1);
                  const nextObjs = currentPage.objects.map((o) =>
                    o.id === obj.id
                      ? { ...o, x: node.x(), y: node.y(), fontSize: Math.max(10, Math.round((o.fontSize || 18) * scaleX)) }
                      : o
                  );
                  commitPageUpdate({ ...currentPage, objects: nextObjs }, true);
                }}
              />
            ))}

            {tool === 'select' && <Transformer ref={trRef} />}

            {/* Clear Area Selection Preview */}
            {clearBox && (
              <Rect
                x={Math.min(clearBox.x, clearBox.x + clearBox.w)}
                y={Math.min(clearBox.y, clearBox.y + clearBox.h)}
                width={Math.abs(clearBox.w)}
                height={Math.abs(clearBox.h)}
                fill="rgba(185, 28, 28, 0.12)"
                stroke="#b91c1c"
                dash={[6, 4]}
                strokeWidth={1.5}
              />
            )}

            {/* Direct AI Correction Annotations Overlay (never erases original student strokes!) */}
            {showAnnotations &&
              pageAnnotations.map((ann) => {
                if (!ann.bbox) return null;
                const isErr = ann.severity === 'error';
                const isWarn = ann.severity === 'warning';
                const strokeCol = isErr ? '#dc2626' : isWarn ? '#d97706' : '#16a34a';
                const fillCol = isErr
                  ? 'rgba(220, 38, 38, 0.08)'
                  : isWarn
                  ? 'rgba(217, 119, 6, 0.08)'
                  : 'rgba(22, 163, 74, 0.08)';
                return (
                  <Group key={ann.id} listening={false}>
                    <Rect
                      x={ann.bbox.x}
                      y={ann.bbox.y}
                      width={ann.bbox.width}
                      height={ann.bbox.height}
                      fill={fillCol}
                      stroke={strokeCol}
                      strokeWidth={2}
                      cornerRadius={6}
                    />
                    {isErr && ann.bbox.arrow_from_x && ann.bbox.arrow_from_y && (
                      <>
                        <Arrow
                          points={[
                            ann.bbox.arrow_from_x,
                            ann.bbox.arrow_from_y,
                            ann.bbox.x + ann.bbox.width + 4,
                            ann.bbox.y + ann.bbox.height / 2,
                          ]}
                          stroke={strokeCol}
                          fill={strokeCol}
                          strokeWidth={2}
                          pointerLength={7}
                          pointerWidth={7}
                        />
                        <Text
                          x={ann.bbox.arrow_from_x + 6}
                          y={ann.bbox.y + 4}
                          width={250}
                          text={`${ann.error_category || 'Correction'}: ${ann.suggested_expression || ann.comment}`}
                          fontSize={12}
                          fontStyle="bold"
                          fill={strokeCol}
                        />
                      </>
                    )}
                  </Group>
                );
              })}
          </Layer>
        </Stage>
      </div>

      {/* Multi-page Controls */}
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex flex-wrap items-center gap-1.5">
          {safePages.map((pg, idx) => (
            <button
              key={pg.page_id}
              type="button"
              onClick={() => setActiveIdx(idx)}
              className={`px-3 py-1 rounded-lg border font-medium transition-colors ${
                idx === activeIdx
                  ? 'bg-[var(--accent-primary)] text-white dark:text-[#06211e] border-[var(--accent-primary)]'
                  : 'bg-[var(--bg-surface)] text-[var(--text-secondary)] border-[var(--border-subtle)]'
              }`}
            >
              {pg.name} ({pg.strokes.length})
            </button>
          ))}
          <button
            type="button"
            onClick={addPage}
            className="yeti-btn-secondary px-2.5 py-1 flex items-center gap-1"
            data-testid="add-canvas-page"
          >
            <Plus className="w-3.5 h-3.5" /> Add Page
          </button>
        </div>

        <button
          type="button"
          onClick={deleteCurrentPage}
          className="text-[var(--status-error)] hover:underline flex items-center gap-1"
        >
          <Trash2 className="w-3.5 h-3.5" /> {safePages.length > 1 ? 'Remove Page' : 'Clear Page'}
        </button>
      </div>
    </div>
  );
};
