import React from 'react';
import type { ModelInfo } from '../types/nids';

export const FeatureImportanceChart: React.FC<{
  features: Array<{ feature: string; importance: number }>;
}> = ({ features }) => {
  const top = features.slice(0, 15);
  const maxVal = Math.max(...top.map((f) => f.importance), 0.01);

  return (
    <div className="space-y-2.5">
      {top.map((item, idx) => {
        const pct = (item.importance / maxVal) * 100;
        return (
          <div key={item.feature} className="grid grid-cols-12 items-center gap-3 text-xs">
            <div className="col-span-5 sm:col-span-4 truncate text-slate-700 font-medium" title={item.feature}>
              <span className="text-slate-400 font-mono tabular-nums mr-1.5">
                {String(idx + 1).padStart(2, '0')}
              </span>
              {item.feature}
            </div>
            <div className="col-span-5 sm:col-span-6 h-2.5 bg-slate-100 rounded-sm overflow-hidden">
              <div
                className="h-full bg-blue-700 rounded-sm transition-all duration-300"
                style={{ width: `${Math.max(pct, 1.5)}%` }}
              />
            </div>
            <div className="col-span-2 text-right font-mono tabular-nums text-slate-600">
              {(item.importance * 100).toFixed(2)}%
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const OptimizationHistoryChart: React.FC<{
  history: ModelInfo['optimization_history'];
}> = ({ history }) => {
  if (!history.length) return null;

  const width = 640;
  const height = 220;
  const padLeft = 56;
  const padRight = 24;
  const padTop = 20;
  const padBottom = 34;

  const scores = history.map((h) => h.f1);
  const minY = Math.min(...scores, 0.98) - 0.002;
  const maxY = Math.min(1.0, Math.max(...scores) + 0.002);

  const plotW = width - padLeft - padRight;
  const plotH = height - padTop - padBottom;

  const points = history.map((h, i) => {
    const x = padLeft + (i / Math.max(history.length - 1, 1)) * plotW;
    const y = padTop + ((maxY - h.f1) / Math.max(maxY - minY, 1e-6)) * plotH;
    return { x, y, ...h };
  });

  const polylinePoints = points.map((p) => `${p.x},${p.y}`).join(' ');
  const yTicks = [minY, (minY + maxY) / 2, maxY];

  return (
    <div className="w-full overflow-x-auto">
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full min-w-[460px] h-auto" role="img" aria-label="Hyper-Heuristic Optimization History">
        {yTicks.map((tick, i) => {
          const y = padTop + ((maxY - tick) / Math.max(maxY - minY, 1e-6)) * plotH;
          return (
            <g key={i}>
              <line x1={padLeft} y1={y} x2={width - padRight} y2={y} stroke="#e2e8f0" strokeDasharray="3 3" />
              <text x={padLeft - 8} y={y + 4} textAnchor="end" className="fill-slate-500 text-[11px] font-mono">
                {tick.toFixed(4)}
              </text>
            </g>
          );
        })}

        <polyline
          fill="none"
          stroke="#1d4ed8"
          strokeWidth="2.25"
          strokeLinejoin="round"
          points={polylinePoints}
        />

        {points.map((p) => (
          <g key={p.iteration}>
            <circle
              cx={p.x}
              cy={p.y}
              r={p.is_best ? 5.5 : 4}
              fill={p.is_best ? '#16a34a' : '#1d4ed8'}
              stroke="#ffffff"
              strokeWidth="1.5"
            />
            <text x={p.x} y={height - 10} textAnchor="middle" className="fill-slate-500 text-[11px] font-mono">
              #{p.iteration}
            </text>
          </g>
        ))}
      </svg>
    </div>
  );
};

export const ConfusionMatrixGrid: React.FC<{
  title: string;
  matrix: number[][];
}> = ({ title, matrix }) => {
  const tn = matrix[0]?.[0] ?? 0;
  const fp = matrix[0]?.[1] ?? 0;
  const fn = matrix[1]?.[0] ?? 0;
  const tp = matrix[1]?.[1] ?? 0;

  return (
    <div className="border border-slate-200 rounded-lg bg-white p-5">
      <h4 className="text-sm font-semibold text-slate-900 mb-4">{title}</h4>
      <div className="grid grid-cols-3 gap-2 text-xs">
        <div />
        <div className="text-center font-medium text-slate-500 pb-1">Pred: BENIGN</div>
        <div className="text-center font-medium text-slate-500 pb-1">Pred: ATTACK</div>

        <div className="flex items-center font-medium text-slate-500 pr-2">Actual: BENIGN</div>
        <div className="bg-emerald-50 border border-emerald-200 rounded-md p-3 text-center">
          <div className="font-mono text-base font-semibold tabular-nums text-emerald-900">
            {tn.toLocaleString()}
          </div>
          <div className="text-[11px] text-emerald-700 mt-0.5">True Negative</div>
        </div>
        <div className="bg-amber-50 border border-amber-200 rounded-md p-3 text-center">
          <div className="font-mono text-base font-semibold tabular-nums text-amber-900">
            {fp.toLocaleString()}
          </div>
          <div className="text-[11px] text-amber-700 mt-0.5">False Positive</div>
        </div>

        <div className="flex items-center font-medium text-slate-500 pr-2">Actual: ATTACK</div>
        <div className="bg-red-50 border border-red-200 rounded-md p-3 text-center">
          <div className="font-mono text-base font-semibold tabular-nums text-red-900">
            {fn.toLocaleString()}
          </div>
          <div className="text-[11px] text-red-700 mt-0.5">False Negative</div>
        </div>
        <div className="bg-emerald-50 border border-emerald-200 rounded-md p-3 text-center">
          <div className="font-mono text-base font-semibold tabular-nums text-emerald-900">
            {tp.toLocaleString()}
          </div>
          <div className="text-[11px] text-emerald-700 mt-0.5">True Positive</div>
        </div>
      </div>
    </div>
  );
};
