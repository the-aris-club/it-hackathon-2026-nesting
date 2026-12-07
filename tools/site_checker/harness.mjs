import fs from "node:fs";
import path from "node:path";

const workerPath = process.argv[2];
globalThis.self = { postMessage() {}, onmessage: null };
const workerCode = fs.readFileSync(workerPath, "utf8") + "\nglobalThis.__Mt = Mt; globalThis.__xt = xt;";
new Function(workerCode)();
const Mt = globalThis.__Mt;

function buildProblem(input) {
  const pieces = input.pieces.map((p) => {
    let polygon, circleRadius;
    if (p.radius !== undefined || p.shape === "circle") {
      circleRadius = p.radius;
      const cx = (p.x0 ?? 0) + p.radius, cy = (p.y0 ?? 0) + p.radius;
      polygon = Array.from({ length: 128 }, (_, i) => [cx + p.radius * Math.cos(i * Math.PI / 64), cy + p.radius * Math.sin(i * Math.PI / 64)]);
    } else {
      polygon = p.vertices.filter((v, i, a) => i === 0 || v[0] !== a[i - 1][0] || v[1] !== a[i - 1][1]);
      if (polygon.length > 1 && polygon[0][0] === polygon.at(-1)[0] && polygon[0][1] === polygon.at(-1)[1]) polygon.pop();
    }
    return { id: p.id, label: p.id, count: p.quantity ?? p.count ?? 1, polygon, circleRadius };
  });
  return { L: input.L ?? 6000, W: input.W ?? 1500, g: 1, pieces };
}

function centroid(poly) {
  let a = 0, cx = 0, cy = 0;
  for (let i = 0; i < poly.length; i++) {
    const [x1, y1] = poly[i], [x2, y2] = poly[(i + 1) % poly.length];
    const cross = x1 * y2 - x2 * y1;
    a += cross; cx += (x1 + x2) * cross; cy += (y1 + y2) * cross;
  }
  if (a === 0) return [0, 0];
  return [cx / (3 * a), cy / (3 * a)];
}

function toItems(problem, solution) {
  const byId = new Map(problem.pieces.map((p) => [p.id, p]));
  return solution.placements.map((placed, uid) => {
    const piece = byId.get(placed.piece_id);
    if (!piece) throw new Error(`unknown piece ${placed.piece_id}`);
    if (piece.circleRadius !== undefined) {
      const [cx, cy] = placed.center;
      return { uid, kit: placed.set_id, piece: piece.id, rot: 0, x: cx - piece.circleRadius, y: cy - piece.circleRadius };
    }
    const src = piece.polygon, dst = placed.vertices;
    if (src.length !== dst.length) throw new Error(`vertex count mismatch for ${piece.id}`);
    const [scx, scy] = centroid(src), [dcx, dcy] = centroid(dst);
    const radius = Math.max(...src.map(([x, y]) => Math.hypot(x - scx, y - scy)));
    let sumRe = 0, sumIm = 0;
    for (let i = 0; i < src.length; i++) {
      const sx = src[i][0] - scx, sy = src[i][1] - scy;
      const dx = dst[i][0] - dcx, dy = dst[i][1] - dcy;
      sumRe += dx * sx + dy * sy;
      sumIm += dy * sx - dx * sy;
    }
    const rot = ((Math.atan2(sumIm, sumRe) * 180 / Math.PI) % 360 + 360) % 360;
    return { uid, kit: placed.set_id, piece: piece.id, rot, x: dcx - radius, y: dcy - radius };
  });
}

function check(input, solution) {
  const problem = buildProblem(input);
  const sources = [{ name: "shirt", pieces: problem.pieces.map((p) => ({ id: p.id, count: p.count })) }];
  const items = toItems(problem, solution);
  const result = Mt({ problem, sources, items, cutItems: [] });
  const raw = globalThis.__xt(problem, { placements: items });
  result.gapPairs = (raw.errors ?? []).filter((e) => e.code === "GAP_VIOLATION").map((e) => e.placements);
  return result;
}

const cases = JSON.parse(process.argv[3]);
const results = [];
for (const c of cases) {
  const input = JSON.parse(fs.readFileSync(c.input, "utf8"));
  const solution = JSON.parse(fs.readFileSync(c.solution, "utf8"));
  try {
    const r = check(input, solution);
    results.push({ input: path.basename(c.input), solution: path.basename(c.solution), placements: solution.placements.length, valid: r.valid, n: r.n, WA: r.WA, util: r.util, errorCount: r.errorCount, gapPairs: r.gapPairs, firstErrors: r.firstErrors?.map((e) => ({ code: e.code, message: e.message })) });
  } catch (error) {
    results.push({ input: path.basename(c.input), solution: path.basename(c.solution), error: String(error) });
  }
}
console.log(JSON.stringify(results, null, 2));