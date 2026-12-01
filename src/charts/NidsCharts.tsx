import React from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import type {
  ModelComparisonResponse,
  OptimizationResultsResponse,
} from '../types/nids';

const TOOLTIP_STYLE = {
  backgroundColor: '#0f172a',
  borderColor: '#1e293b',
  borderRadius: '8px',
  color: '#f1f5f9',
  fontSize: '12px',
};

export const TrafficSplitChart: React.FC<{
  benign: number;
  malicious: number;
}> = ({ benign, malicious }) => {
  const data = [
    { name: 'BENIGN', value: benign, color: '#10b981' },
    { name: 'ATTACK (14 Categories)', value: malicious, color: '#ef4444' },
  ];

  return (
    <div className="h-60 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={58}
            outerRadius={86}
            paddingAngle={3}
            dataKey="value"
            stroke="none"
          >
            {data.map((entry) => (
              <Cell key={entry.name} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={TOOLTIP_STYLE}
            formatter={(val: unknown) => Number(val).toLocaleString()}
          />
          <Legend
            verticalAlign="bottom"
            iconType="circle"
            formatter={(val) => <span className="text-xs text-slate-300">{val}</span>}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
};

export const ClassProbabilityChart: React.FC<{
  probabilities: Array<{ class_name: string; probability: number; is_attack: boolean }>;
}> = ({ probabilities }) => {
  const top = probabilities.slice(0, 8).map((item) => ({
    name: item.class_name,
    pct: Number((item.probability * 100).toFixed(2)),
    is_attack: item.is_attack,
  }));

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={top} layout="vertical" margin={{ top: 4, right: 24, left: 16, bottom: 4 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" horizontal={false} />
          <XAxis
            type="number"
            domain={[0, 100]}
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            tickFormatter={(v) => `${v}%`}
          />
          <YAxis
            type="category"
            dataKey="name"
            width={150}
            tick={{ fill: '#cbd5e1', fontSize: 11 }}
          />
          <Tooltip
            contentStyle={TOOLTIP_STYLE}
            formatter={(v: unknown) => [`${Number(v).toFixed(2)}%`, 'Probability']}
          />
          <Bar dataKey="pct" radius={[0, 4, 4, 0]}>
            {top.map((entry) => (
              <Cell
                key={entry.name}
                fill={entry.is_attack ? '#ef4444' : '#10b981'}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export const ModelComparisonBarChart: React.FC<{
  comparison: ModelComparisonResponse['summary_comparison'];
}> = ({ comparison }) => {
  const metricKeys = new Set([
    'accuracy',
    'precision_macro',
    'recall_macro',
    'macro_f1',
    'weighted_f1',
  ]);
  const data = comparison
    .filter((r) => metricKeys.has(r.key))
    .map((r) => ({
      metric: r.metric.replace('Macro ', 'Macro\n'),
      Baseline: Number((r.baseline * 100).toFixed(2)),
      Optimized: Number((r.optimized * 100).toFixed(2)),
    }));

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
          <XAxis dataKey="metric" tick={{ fill: '#94a3b8', fontSize: 11 }} />
          <YAxis
            domain={[0, 100]}
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            tickFormatter={(v) => `${v}%`}
          />
          <Tooltip
            contentStyle={TOOLTIP_STYLE}
            formatter={(v: unknown) => `${Number(v).toFixed(2)}%`}
          />
          <Legend
            formatter={(val) => <span className="text-xs text-slate-300">{val}</span>}
          />
          <Bar dataKey="Baseline" fill="#475569" radius={[4, 4, 0, 0]} />
          <Bar dataKey="Optimized" fill="#06b6d4" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export const OptimizationConvergenceChart: React.FC<{
  history: OptimizationResultsResponse['history'];
}> = ({ history }) => {
  const data = history.map((h) => ({
    iter: `#${h.iteration} (${h.heuristic})`,
    candidate: Number((h.validation_macro_f1 * 100).toFixed(3)),
    best: Number((h.best_so_far * 100).toFixed(3)),
  }));

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
          <XAxis dataKey="iter" tick={{ fill: '#94a3b8', fontSize: 10 }} />
          <YAxis
            domain={['auto', 'auto']}
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            tickFormatter={(v) => `${v}%`}
          />
          <Tooltip
            contentStyle={TOOLTIP_STYLE}
            formatter={(v: unknown) => `${Number(v).toFixed(3)}%`}
          />
          <Legend
            formatter={(val) => <span className="text-xs text-slate-300">{val}</span>}
          />
          <Line
            type="monotone"
            dataKey="candidate"
            name="Candidate Val Macro F1"
            stroke="#64748b"
            strokeWidth={2}
            dot={{ r: 3.5, fill: '#94a3b8' }}
          />
          <Line
            type="monotone"
            dataKey="best"
            name="Best-So-Far Val Macro F1"
            stroke="#14b8a6"
            strokeWidth={2.5}
            dot={{ r: 4, fill: '#14b8a6' }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

export const HeuristicComparisonChart: React.FC<{
  heuristics: OptimizationResultsResponse['heuristic_comparison'];
}> = ({ heuristics }) => {
  const data = heuristics.map((h) => ({
    heuristic: h.heuristic,
    Best: Number((h.best_macro_f1 * 100).toFixed(3)),
    Mean: Number((h.mean_macro_f1 * 100).toFixed(3)),
  }));

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 10, right: 16, left: 0, bottom: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
          <XAxis dataKey="heuristic" tick={{ fill: '#cbd5e1', fontSize: 12 }} />
          <YAxis
            domain={['auto', 'auto']}
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            tickFormatter={(v) => `${v}%`}
          />
          <Tooltip
            contentStyle={TOOLTIP_STYLE}
            formatter={(v: unknown) => `${Number(v).toFixed(3)}%`}
          />
          <Legend
            formatter={(val) => <span className="text-xs text-slate-300">{val}</span>}
          />
          <Bar dataKey="Best" name="Best Val Macro F1" fill="#06b6d4" radius={[4, 4, 0, 0]} />
          <Bar dataKey="Mean" name="Mean Val Macro F1" fill="#334155" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export const MulticlassConfusionHeatmap: React.FC<{
  matrix: number[][];
  classNames: string[];
}> = ({ matrix, classNames }) => {
  const shortLabel = (name: string) =>
    name
      .replace('Web Attack - ', 'Web:')
      .replace('DoS ', '')
      .replace('Slowhttptest', 'SlowHTTP')
      .replace('Brute Force', 'BruteF')
      .replace('Sql Injection', 'SQLi');

  return (
    <div className="overflow-x-auto">
      <table className="border-collapse text-[11px] font-mono tabular-nums">
        <thead>
          <tr>
            <th className="p-1.5 text-left text-slate-400 font-sans">Actual \ Pred</th>
            {classNames.map((name) => (
              <th
                key={name}
                title={name}
                className="p-1.5 text-center text-slate-400 font-medium max-w-[68px] truncate"
              >
                {shortLabel(name)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {matrix.map((row, rIdx) => {
            const rowSum = row.reduce((a, b) => a + b, 0) || 1;
            return (
              <tr key={classNames[rIdx]}>
                <td
                  className="p-1.5 pr-3 text-slate-300 font-sans font-medium whitespace-nowrap"
                  title={classNames[rIdx]}
                >
                  {shortLabel(classNames[rIdx])}
                </td>
                {row.map((val, cIdx) => {
                  const ratio = val / rowSum;
                  const isDiag = rIdx === cIdx;
                  let bg = 'bg-slate-900/60 text-slate-500';
                  if (val > 0 && isDiag) {
                    bg =
                      ratio >= 0.9
                        ? 'bg-emerald-500/25 text-emerald-300 border border-emerald-500/40'
                        : 'bg-cyan-500/25 text-cyan-200 border border-cyan-500/40';
                  } else if (val > 0 && !isDiag) {
                    bg = 'bg-red-500/20 text-red-300 border border-red-500/30';
                  }
                  return (
                    <td
                      key={cIdx}
                      title={`Actual: ${classNames[rIdx]} | Pred: ${classNames[cIdx]} | Count: ${val}`}
                      className={`p-1.5 text-center min-w-[44px] ${bg}`}
                    >
                      {val}
                    </td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
};
