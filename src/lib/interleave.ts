/**
 * Round-robin over groups, keeping each group's own order: [a1,a2,b1,c1,c2] by group → a1,b1,c1,a2,c2.
 * Mixing topics this way (interleaving) makes each answer start with "which idea is this?",
 * which is what a real interview or exam asks of you.
 */
export function interleave<T>(items: readonly T[], groupOf: (x: T) => string): T[] {
  const groups = new Map<string, T[]>();
  for (const it of items) {
    const k = groupOf(it);
    const g = groups.get(k);
    if (g) g.push(it);
    else groups.set(k, [it]);
  }
  const lists = [...groups.values()];
  const out: T[] = [];
  for (let round = 0; out.length < items.length; round++) {
    for (const g of lists) if (round < g.length) out.push(g[round]);
  }
  return out;
}
