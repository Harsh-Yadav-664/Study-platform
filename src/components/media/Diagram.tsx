import type { DiagramMedia } from "@/content/roadmap/schema";

const ROW_H = 54;
const GAP_X = 58;
const GAP_Y = 30;
const PAD = 10;

const TONE: Record<DiagramMedia["boxes"][number]["tone"], { fill: string; stroke: string; text: string }> = {
  plain: { fill: "var(--color-paper-2)", stroke: "var(--color-ink)", text: "var(--color-ink)" },
  name: { fill: "var(--color-mustard-soft)", stroke: "var(--color-ink)", text: "var(--color-ink)" },
  object: { fill: "var(--color-moss-soft)", stroke: "var(--color-moss)", text: "var(--color-ink)" },
  accent: { fill: "var(--color-red-soft)", stroke: "var(--color-red)", text: "var(--color-ink)" },
  muted: { fill: "var(--color-paper-3)", stroke: "var(--color-rule)", text: "var(--color-ink-3)" },
};

type Rect = { x: number; y: number; w: number; h: number };

/** Where the line from the centre of r towards (tx, ty) leaves the box. */
function edge(r: Rect, tx: number, ty: number): [number, number] {
  const cx = r.x + r.w / 2;
  const cy = r.y + r.h / 2;
  const dx = tx - cx;
  const dy = ty - cy;
  if (dx === 0 && dy === 0) return [cx, cy];
  const sx = dx === 0 ? Infinity : r.w / 2 / Math.abs(dx);
  const sy = dy === 0 ? Infinity : r.h / 2 / Math.abs(dy);
  const s = Math.min(sx, sy);
  return [cx + dx * s, cy + dy * s];
}

/** Our own boxes-and-arrows diagrams, drawn as SVG from the content files. */
export function Diagram({ d }: { d: DiagramMedia }) {
  const cols = [...new Set(d.boxes.map((b) => b.col))].sort((a, b) => a - b);
  const rows = [...new Set(d.boxes.map((b) => b.row))].sort((a, b) => a - b);
  const need = (b: DiagramMedia["boxes"][number]) => Math.max(b.label.length * 8.1, (b.sub?.length ?? 0) * 6.7) + 28;
  const colW = cols.map((c) => Math.max(92, ...d.boxes.filter((b) => b.col === c).map(need)));
  const colX = colW.map((_, i) => PAD + colW.slice(0, i).reduce((s, w) => s + w + GAP_X, 0));
  const width = colX[colX.length - 1] + colW[colW.length - 1] + PAD;
  const height = PAD * 2 + rows.length * ROW_H + (rows.length - 1) * GAP_Y;

  const rect = new Map<string, Rect>();
  for (const b of d.boxes) {
    const ci = cols.indexOf(b.col);
    const w = Math.max(92, need(b));
    rect.set(b.id, { x: colX[ci] + (colW[ci] - w) / 2, y: PAD + rows.indexOf(b.row) * (ROW_H + GAP_Y), w, h: ROW_H });
  }
  const id = `dg-${d.title.replace(/[^a-z0-9]+/gi, "-").toLowerCase()}`;

  return (
    <figure className="diagram">
      <div className="overflow-x-auto">
        <svg
          viewBox={`0 0 ${width} ${height}`}
          style={{ minWidth: Math.min(width, 560) }}
          className="w-full h-auto max-h-[340px]"
          role="img"
          aria-label={`${d.title}. ${d.caption}`}
        >
          <defs>
            <marker id={`${id}-head`} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
              <path d="M0,0 L10,5 L0,10 z" fill="var(--color-ink-2)" />
            </marker>
          </defs>
          {d.arrows.map((a, i) => {
            const ra = rect.get(a.from)!;
            const rb = rect.get(a.to)!;
            const back = d.arrows.some((o) => o.from === a.to && o.to === a.from);
            const [ax, ay] = [ra.x + ra.w / 2, ra.y + ra.h / 2];
            const [bx, by] = [rb.x + rb.w / 2, rb.y + rb.h / 2];
            const len = Math.hypot(bx - ax, by - ay) || 1;
            const off = back ? 7 : 0;
            const [nx, ny] = [(-(by - ay) / len) * off, ((bx - ax) / len) * off];
            const [x1, y1] = edge(ra, bx + nx, by + ny);
            const [x2, y2] = edge(rb, ax + nx, ay + ny);
            const [p1, p2] = [x1 + nx, y1 + ny];
            const [q1, q2] = [x2 + nx, y2 + ny];
            const mx = (p1 + q1) / 2;
            const my = (p2 + q2) / 2;
            return (
              <g key={i} className="dg-arrow" style={{ ["--i" as string]: i + d.boxes.length } as React.CSSProperties}>
                <line
                  x1={p1}
                  y1={p2}
                  x2={q1}
                  y2={q2}
                  stroke="var(--color-ink-2)"
                  strokeWidth={1.5}
                  strokeDasharray={a.dashed ? "5 4" : undefined}
                  markerEnd={`url(#${id}-head)`}
                />
                {a.label && (
                  <g>
                    <rect
                      x={mx - a.label.length * 3.3 - 5}
                      y={my - 9}
                      width={a.label.length * 6.6 + 10}
                      height={17}
                      rx={3}
                      fill="var(--color-paper)"
                    />
                    <text x={mx} y={my + 4} textAnchor="middle" fontSize={11} fontFamily="var(--font-mono)" fill="var(--color-ink-2)">
                      {a.label}
                    </text>
                  </g>
                )}
              </g>
            );
          })}
          {d.boxes.map((b, i) => {
            const r = rect.get(b.id)!;
            const t = TONE[b.tone];
            return (
              <g key={b.id} className="dg-box" style={{ ["--i" as string]: i } as React.CSSProperties}>
                <rect x={r.x} y={r.y} width={r.w} height={r.h} rx={6} fill={t.fill} stroke={t.stroke} strokeWidth={1.5} />
                <text
                  x={r.x + r.w / 2}
                  y={r.y + (b.sub ? 23 : 32)}
                  textAnchor="middle"
                  fontSize={13.5}
                  fontWeight={600}
                  fontFamily="var(--font-mono)"
                  fill={t.text}
                >
                  {b.label}
                </text>
                {b.sub && (
                  <text x={r.x + r.w / 2} y={r.y + 41} textAnchor="middle" fontSize={11.5} fontFamily="var(--font-sans)" fill="var(--color-ink-3)">
                    {b.sub}
                  </text>
                )}
              </g>
            );
          })}
        </svg>
      </div>
      <figcaption className="mt-2 text-[13.5px] text-ink-2">
        <span className="font-semibold text-ink">{d.title}.</span> {d.caption}
      </figcaption>
    </figure>
  );
}
