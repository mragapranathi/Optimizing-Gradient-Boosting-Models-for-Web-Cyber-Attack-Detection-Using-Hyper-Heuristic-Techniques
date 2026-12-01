import React, { useState } from 'react';
import {
  HeuristicComparisonChart,
  ModelComparisonBarChart,
  MulticlassConfusionHeatmap,
  OptimizationConvergenceChart,
} from '../charts/NidsCharts';
import type {
  ModelComparisonResponse,
  ModelMetricsResponse,
  OptimizationResultsResponse,
} from '../types/nids';

interface EvaluationPageProps {
  metrics: ModelMetricsResponse | null;
  comparison: ModelComparisonResponse | null;
  optimization: OptimizationResultsResponse | null;
  loading: boolean;
}

export const EvaluationPage: React.FC<EvaluationPageProps> = ({
  metrics,
  comparison,
  optimization,
  loading,
}) => {
  const [selectedView, setSelectedView] = useState<'optimized' | 'baseline'>('optimized');

  if (loading || !metrics || !comparison || !optimization) {
    return (
      <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-12 text-center text-sm text-slate-400">
        Loading 15-class model evaluation benchmarks and H1–H4 optimization history…
      </div>
    );
  }

  const activeData = selectedView === 'optimized' ? metrics.optimized : metrics.baseline;

  return (
    <div className="space-y-6">
      {/* Header + Model Toggle */}
      <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-50">
            Multiclass Model Evaluation & Optimization
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Untouched 20% test partition ({metrics.dataset.split_counts.test_rows.toLocaleString()} flows across 15 CICIDS2017 classes).
          </p>
        </div>

        <div className="flex items-center gap-1 p-1 bg-slate-900 border border-slate-800 rounded-lg self-start">
          <button
            type="button"
            onClick={() => setSelectedView('optimized')}
            className={`px-4 py-2 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
              selectedView === 'optimized'
                ? 'bg-cyan-500 text-slate-950 font-semibold'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            Optimized XGBoost
          </button>
          <button
            type="button"
            onClick={() => setSelectedView('baseline')}
            className={`px-4 py-2 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
              selectedView === 'baseline'
                ? 'bg-cyan-500 text-slate-950 font-semibold'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            Baseline XGBoost
          </button>
        </div>
      </div>

      {/* Selected Model Metric Strip */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4">
        {[
          ['Accuracy', `${(activeData.metrics.accuracy * 100).toFixed(3)}%`],
          ['Macro F1', `${(activeData.metrics.macro_f1 * 100).toFixed(3)}%`],
          ['Weighted F1', `${(activeData.metrics.weighted_f1 * 100).toFixed(3)}%`],
          ['Log Loss', activeData.metrics.log_loss.toFixed(5)],
          ['Train Time', `${activeData.metrics.train_time_seconds.toFixed(2)}s`],
          ['Inference Time', `${activeData.metrics.prediction_time_seconds.toFixed(3)}s`],
        ].map(([label, val]) => (
          <div key={label} className="bg-[#0F172A] border border-slate-800 rounded-xl p-4">
            <div className="text-xs text-slate-400">{label}</div>
            <div className="mt-1.5 text-lg sm:text-xl font-bold font-mono tabular-nums text-cyan-300">
              {val}
            </div>
          </div>
        ))}
      </div>

      {/* Comparison Charts + Table */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-6 bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-3">
          <h2 className="text-base font-semibold text-slate-100">
            Baseline vs. Optimized Performance Chart
          </h2>
          <ModelComparisonBarChart comparison={comparison.summary_comparison} />
        </div>

        <div className="lg:col-span-6 bg-[#0F172A] border border-slate-800 rounded-xl overflow-hidden">
          <div className="px-6 py-4 border-b border-slate-800">
            <h2 className="text-base font-semibold text-slate-100">
              Full Metric & Timing Comparison
            </h2>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs sm:text-sm text-left">
              <thead className="bg-slate-900/70 text-xs text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-2.5 px-4">Metric</th>
                  <th className="py-2.5 px-4 text-right">Baseline</th>
                  <th className="py-2.5 px-4 text-right">Optimized</th>
                  <th className="py-2.5 px-4 text-right">Delta</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/80">
                {comparison.summary_comparison.map((row) => {
                  const isTimeOrLoss =
                    row.key === 'log_loss' ||
                    row.key === 'train_time_seconds' ||
                    row.key === 'prediction_time_seconds';
                  const good = isTimeOrLoss ? row.delta <= 0 : row.delta >= 0;
                  return (
                    <tr key={row.key}>
                      <td className="py-2.5 px-4 font-medium text-slate-200">{row.metric}</td>
                      <td className="py-2.5 px-4 text-right font-mono tabular-nums text-slate-400">
                        {row.baseline.toFixed(4)}
                      </td>
                      <td className="py-2.5 px-4 text-right font-mono tabular-nums font-semibold text-cyan-300">
                        {row.optimized.toFixed(4)}
                      </td>
                      <td
                        className={`py-2.5 px-4 text-right font-mono tabular-nums ${
                          good ? 'text-emerald-400' : 'text-amber-400'
                        }`}
                      >
                        {row.delta >= 0 ? `+${row.delta.toFixed(4)}` : row.delta.toFixed(4)}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* Per-Class Classification Report (focus on minority categories) */}
      <div className="bg-[#0F172A] border border-slate-800 rounded-xl overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-slate-100">
              Per-Class Classification Report ({selectedView === 'optimized' ? 'Optimized XGBoost' : 'Baseline XGBoost'})
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Precision, recall, F1-score, and test support across all 15 classes including minority attack types.
            </p>
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-xs sm:text-sm text-left">
            <thead className="bg-slate-900/70 text-xs text-slate-400 border-b border-slate-800">
              <tr>
                <th className="py-3 px-6">Class Category</th>
                <th className="py-3 px-6 text-right">Precision</th>
                <th className="py-3 px-6 text-right">Recall</th>
                <th className="py-3 px-6 text-right">F1-Score</th>
                <th className="py-3 px-6 text-right">Test Support</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {activeData.metrics.per_class_report.map((row) => (
                <tr key={row.class_name} className="hover:bg-slate-800/40">
                  <td className="py-2.5 px-6 font-medium text-slate-100">{row.class_name}</td>
                  <td className="py-2.5 px-6 text-right font-mono tabular-nums text-slate-300">
                    {(row.precision * 100).toFixed(2)}%
                  </td>
                  <td className="py-2.5 px-6 text-right font-mono tabular-nums text-slate-300">
                    {(row.recall * 100).toFixed(2)}%
                  </td>
                  <td
                    className={`py-2.5 px-6 text-right font-mono tabular-nums font-semibold ${
                      row.f1_score >= 0.9
                        ? 'text-emerald-400'
                        : row.f1_score >= 0.7
                        ? 'text-cyan-300'
                        : 'text-amber-400'
                    }`}
                  >
                    {(row.f1_score * 100).toFixed(2)}%
                  </td>
                  <td className="py-2.5 px-6 text-right font-mono tabular-nums text-slate-400">
                    {row.support.toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* 15x15 Confusion Matrix Heatmap */}
      <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-4">
        <div>
          <h2 className="text-base font-semibold text-slate-100">
            15×15 Multiclass Confusion Matrix ({selectedView === 'optimized' ? 'Optimized XGBoost' : 'Baseline XGBoost'})
          </h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Hover any cell for exact class names and counts. Diagonal cells represent correct multiclass predictions.
          </p>
        </div>
        <MulticlassConfusionHeatmap
          matrix={activeData.metrics.confusion_matrix}
          classNames={metrics.class_names}
        />
      </div>

      {/* Hyper-Heuristic Optimization Results (H1-H4) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-4">
          <div>
            <h2 className="text-base font-semibold text-slate-100">
              Hyper-Heuristic Convergence (Validation Macro F1)
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              12 search iterations on the validation split (test set strictly untouched). Initial: {(optimization.initial_validation_macro_f1 * 100).toFixed(3)}% → Best: {(optimization.best_validation_macro_f1 * 100).toFixed(3)}%.
            </p>
          </div>
          <OptimizationConvergenceChart history={optimization.history} />
        </div>

        <div className="lg:col-span-5 bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-4">
          <div>
            <h2 className="text-base font-semibold text-slate-100">
              Heuristic Strategy Comparison (H1–H4)
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Best and mean Validation Macro F1 achieved per low-level search heuristic.
            </p>
          </div>
          <HeuristicComparisonChart heuristics={optimization.heuristic_comparison} />

          <div className="divide-y divide-slate-800 text-xs pt-2">
            {optimization.heuristic_comparison.map((h) => (
              <div key={h.heuristic} className="py-2 flex items-center justify-between gap-2">
                <div>
                  <span className="font-mono font-semibold text-cyan-400">{h.heuristic}</span>
                  <span className="text-slate-300 ml-2">{h.strategy}</span>
                </div>
                <div className="font-mono tabular-nums text-slate-400 shrink-0">
                  {h.runs} runs · {h.improvements} best
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Selected Hyperparameters Table */}
      <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-4">
        <h2 className="text-base font-semibold text-slate-100">
          Selected Hyperparameter Configuration (9 Search Dimensions)
        </h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
          {Object.entries(optimization.best_params).map(([k, v]) => (
            <div key={k} className="bg-slate-900 border border-slate-800 rounded-lg p-3.5">
              <div className="text-xs font-mono text-slate-400">{k}</div>
              <div className="text-base font-bold font-mono tabular-nums text-cyan-300 mt-1">
                {String(v)}
              </div>
              <div className="text-[11px] font-mono text-slate-500 mt-0.5">
                Baseline: {String(comparison.baseline_params[k])}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
