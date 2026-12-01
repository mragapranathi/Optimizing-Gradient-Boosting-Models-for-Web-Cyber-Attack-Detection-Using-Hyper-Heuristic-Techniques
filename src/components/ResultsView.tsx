import React, { useMemo, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Download,
  FileText,
  History,
  Search,
  ShieldAlert,
  Trash2,
} from 'lucide-react';
import type { AppPage, PredictionHistoryEntry } from '../types/nids';
import { ConfusionMatrixGrid } from './Charts';

interface ResultsViewProps {
  history: PredictionHistoryEntry[];
  activeEntryId: string | null;
  onSelectEntry: (id: string) => void;
  onClearHistory: () => void;
  onNavigate: (page: AppPage) => void;
}

function downloadBlob(content: string, filename: string, mime: string) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

export const ResultsView: React.FC<ResultsViewProps> = ({
  history,
  activeEntryId,
  onSelectEntry,
  onClearHistory,
  onNavigate,
}) => {
  const [verdictFilter, setVerdictFilter] = useState<'all' | 'ATTACK' | 'BENIGN'>('all');
  const [rowSearch, setRowSearch] = useState('');

  const activeEntry =
    history.find((h) => h.id === activeEntryId) ?? history[0] ?? null;

  const filteredBatchRows = useMemo(() => {
    if (!activeEntry?.batchResult) return [];
    const q = rowSearch.trim().toLowerCase();
    return activeEntry.batchResult.results.filter((row) => {
      if (verdictFilter !== 'all' && row.prediction !== verdictFilter) return false;
      if (q) {
        const hay = `${row.row_index} ${row.destination_port} ${row.prediction} ${row.true_label ?? ''}`.toLowerCase();
        return hay.includes(q);
      }
      return true;
    });
  }, [activeEntry, verdictFilter, rowSearch]);

  const handleDownloadJson = () => {
    if (!activeEntry) return;
    const payload = activeEntry.singleResult ?? activeEntry.batchResult;
    downloadBlob(
      JSON.stringify(payload, null, 2),
      `flowsentry_report_${activeEntry.id}.json`,
      'application/json'
    );
  };

  const handleDownloadCsv = () => {
    if (!activeEntry) return;
    if (activeEntry.batchResult) {
      const headers = [
        'row_index',
        'prediction',
        'attack_probability',
        'benign_probability',
        'confidence',
        'risk_level',
        'destination_port',
        'flow_duration',
        'fwd_pkt_len_max',
        'fwd_pkt_len_mean',
        'total_len_fwd_pkts',
      ];
      const lines = [headers.join(',')];
      for (const r of activeEntry.batchResult.results) {
        lines.push(
          [
            r.row_index,
            r.prediction,
            r.attack_probability.toFixed(6),
            r.benign_probability.toFixed(6),
            r.confidence.toFixed(6),
            r.risk_level,
            r.destination_port,
            r.flow_duration,
            r.fwd_pkt_len_max,
            r.fwd_pkt_len_mean,
            r.total_len_fwd_pkts,
          ].join(',')
        );
      }
      downloadBlob(
        lines.join('\n'),
        `flowsentry_batch_${activeEntry.id}.csv`,
        'text/csv'
      );
    } else if (activeEntry.singleResult) {
      const r = activeEntry.singleResult;
      const lines = [
        'metric,value',
        `label,"${activeEntry.label}"`,
        `prediction,${r.prediction}`,
        `target,${r.target}`,
        `attack_probability,${r.attack_probability}`,
        `benign_probability,${r.benign_probability}`,
        `confidence,${r.confidence}`,
        `risk_level,${r.risk_level}`,
      ];
      downloadBlob(
        lines.join('\n'),
        `flowsentry_single_${activeEntry.id}.csv`,
        'text/csv'
      );
    }
  };

  if (!activeEntry) {
    return (
      <div className="bg-white border border-slate-200 rounded-xl p-12 text-center space-y-4">
        <FileText className="w-10 h-10 text-slate-400 mx-auto" />
        <h2 className="text-lg font-semibold text-slate-900">
          No Intrusion Predictions Logged Yet
        </h2>
        <p className="text-sm text-slate-600 max-w-md mx-auto">
          Run a single flow vector or upload a CICIDS-2017 CSV batch to inspect real XGBoost predictions, probabilities, and downloadable reports.
        </p>
        <button
          type="button"
          onClick={() => onNavigate('analyze')}
          className="inline-flex items-center gap-2 px-5 py-2.5 bg-blue-700 hover:bg-blue-800 text-white text-sm font-medium rounded-lg transition-colors cursor-pointer"
        >
          Go to Traffic Analyzer
        </button>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      {/* Main Active Result Viewport */}
      <div className="lg:col-span-9 space-y-6">
        {/* Header & Export Actions */}
        <div className="bg-white border border-slate-200 rounded-xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="min-w-0">
            <div className="text-xs text-slate-500 flex items-center gap-2">
              <span>{activeEntry.mode === 'batch' ? 'Batch CSV Report' : 'Single Flow Report'}</span>
              <span aria-hidden="true">·</span>
              <span className="font-mono">{new Date(activeEntry.timestamp).toLocaleString()}</span>
            </div>
            <h1 className="text-xl font-bold text-slate-900 mt-1 truncate">
              {activeEntry.label}
            </h1>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <button
              type="button"
              onClick={handleDownloadCsv}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Export CSV</span>
            </button>
            <button
              type="button"
              onClick={handleDownloadJson}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Export JSON</span>
            </button>
          </div>
        </div>

        {/* Single Flow Result Details */}
        {activeEntry.singleResult && (
          <>
            <div
              className={`border rounded-xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-6 ${
                activeEntry.singleResult.prediction === 'ATTACK'
                  ? 'bg-red-50/70 border-red-200'
                  : 'bg-emerald-50/70 border-emerald-200'
              }`}
            >
              <div className="flex items-start gap-4">
                {activeEntry.singleResult.prediction === 'ATTACK' ? (
                  <ShieldAlert className="w-9 h-9 text-red-700 shrink-0 mt-0.5" />
                ) : (
                  <CheckCircle2 className="w-9 h-9 text-emerald-700 shrink-0 mt-0.5" />
                )}
                <div>
                  <div className="text-xs font-medium text-slate-600">
                    Classification Verdict
                  </div>
                  <div
                    className={`text-2xl font-bold font-mono mt-0.5 ${
                      activeEntry.singleResult.prediction === 'ATTACK'
                        ? 'text-red-900'
                        : 'text-emerald-900'
                    }`}
                  >
                    {activeEntry.singleResult.prediction}
                  </div>
                  <div className="text-xs text-slate-600 mt-1">
                    Risk Tier: <span className="font-semibold">{activeEntry.singleResult.risk_level}</span>
                    {' · '}
                    Binary Target: <span className="font-mono">{activeEntry.singleResult.target}</span>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-6 shrink-0">
                <div>
                  <div className="text-xs text-slate-500">Confidence</div>
                  <div className="text-xl font-semibold font-mono tabular-nums text-slate-900">
                    {(activeEntry.singleResult.confidence * 100).toFixed(2)}%
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-500">Attack Prob</div>
                  <div className="text-xl font-semibold font-mono tabular-nums text-red-700">
                    {(activeEntry.singleResult.attack_probability * 100).toFixed(2)}%
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-500">Benign Prob</div>
                  <div className="text-xl font-semibold font-mono tabular-nums text-emerald-700">
                    {(activeEntry.singleResult.benign_probability * 100).toFixed(2)}%
                  </div>
                </div>
              </div>
            </div>

            {/* Probability Bar */}
            <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-3">
              <div className="flex items-center justify-between text-xs font-medium text-slate-600">
                <span>Benign Probability ({(activeEntry.singleResult.benign_probability * 100).toFixed(2)}%)</span>
                <span>Attack Probability ({(activeEntry.singleResult.attack_probability * 100).toFixed(2)}%)</span>
              </div>
              <div className="h-3 bg-emerald-600 rounded-full overflow-hidden flex justify-end">
                <div
                  className="h-full bg-red-600 transition-all duration-300"
                  style={{ width: `${activeEntry.singleResult.attack_probability * 100}%` }}
                />
              </div>
            </div>

            {/* Top Feature Signals */}
            <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
              <div className="px-6 py-4 border-b border-slate-200">
                <h2 className="text-base font-semibold text-slate-900">
                  Top Contributing Feature Signals
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Flow values on the top 10 XGBoost feature drivers compared against training medians.
                </p>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-sm text-left">
                  <thead className="bg-slate-50 text-xs font-medium text-slate-500 border-b border-slate-200">
                    <tr>
                      <th className="py-3 px-6">Feature Name</th>
                      <th className="py-3 px-6 text-right">Importance</th>
                      <th className="py-3 px-6 text-right">Observed Flow Value</th>
                      <th className="py-3 px-6 text-right">Training Median</th>
                      <th className="py-3 px-6 text-right">Z-Score</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200">
                    {activeEntry.singleResult.key_signals.map((sig) => (
                      <tr key={sig.feature} className="hover:bg-slate-50">
                        <td className="py-2.5 px-6 font-medium text-slate-900">{sig.feature}</td>
                        <td className="py-2.5 px-6 text-right font-mono tabular-nums text-blue-700">
                          {(sig.importance * 100).toFixed(2)}%
                        </td>
                        <td className="py-2.5 px-6 text-right font-mono tabular-nums text-slate-900">
                          {sig.value.toLocaleString(undefined, { maximumFractionDigits: 3 })}
                        </td>
                        <td className="py-2.5 px-6 text-right font-mono tabular-nums text-slate-500">
                          {sig.training_median.toLocaleString(undefined, { maximumFractionDigits: 3 })}
                        </td>
                        <td className="py-2.5 px-6 text-right font-mono tabular-nums text-slate-700">
                          {sig.z_score >= 0 ? `+${sig.z_score.toFixed(2)}` : sig.z_score.toFixed(2)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}

        {/* Batch CSV Result Details */}
        {activeEntry.batchResult && (
          <>
            <div className="grid grid-cols-2 sm:grid-cols-4 bg-white border border-slate-200 rounded-xl divide-y sm:divide-y-0 sm:divide-x divide-slate-200">
              <div className="p-5">
                <div className="text-xs text-slate-500">Valid Flows Scored</div>
                <div className="mt-1.5 text-2xl font-semibold font-mono tabular-nums text-slate-900">
                  {activeEntry.batchResult.summary.valid_rows.toLocaleString()}
                </div>
                <div className="text-xs text-slate-400 mt-0.5">
                  {activeEntry.batchResult.summary.dropped_invalid_rows} invalid dropped
                </div>
              </div>
              <div className="p-5">
                <div className="text-xs text-slate-500">BENIGN Flows</div>
                <div className="mt-1.5 text-2xl font-semibold font-mono tabular-nums text-emerald-700">
                  {activeEntry.batchResult.summary.benign_count.toLocaleString()}
                </div>
                <div className="text-xs text-slate-400 mt-0.5">Nominal traffic</div>
              </div>
              <div className="p-5">
                <div className="text-xs text-slate-500">ATTACK Flows</div>
                <div className="mt-1.5 text-2xl font-semibold font-mono tabular-nums text-red-700">
                  {activeEntry.batchResult.summary.attack_count.toLocaleString()}
                </div>
                <div className="text-xs text-slate-400 mt-0.5">
                  {(activeEntry.batchResult.summary.attack_rate * 100).toFixed(2)}% of batch
                </div>
              </div>
              <div className="p-5">
                <div className="text-xs text-slate-500">Mean Attack Prob</div>
                <div className="mt-1.5 text-2xl font-semibold font-mono tabular-nums text-slate-900">
                  {(activeEntry.batchResult.summary.mean_attack_probability * 100).toFixed(2)}%
                </div>
                <div className="text-xs text-slate-400 mt-0.5">Batch risk mean</div>
              </div>
            </div>

            {activeEntry.batchResult.evaluation && (
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <div className="lg:col-span-6 bg-white border border-slate-200 rounded-xl p-6 space-y-4">
                  <h2 className="text-base font-semibold text-slate-900">
                    Ground-Truth Batch Evaluation
                  </h2>
                  <p className="text-xs text-slate-500">
                    The uploaded CSV contained a <span className="font-mono">Label</span> column. Model accuracy metrics computed on valid rows:
                  </p>
                  <div className="grid grid-cols-2 gap-4 pt-2">
                    <div className="p-3 bg-slate-50 rounded-lg">
                      <div className="text-xs text-slate-500">Accuracy</div>
                      <div className="text-xl font-semibold font-mono tabular-nums text-slate-900">
                        {(activeEntry.batchResult.evaluation.accuracy * 100).toFixed(2)}%
                      </div>
                    </div>
                    <div className="p-3 bg-slate-50 rounded-lg">
                      <div className="text-xs text-slate-500">Precision</div>
                      <div className="text-xl font-semibold font-mono tabular-nums text-slate-900">
                        {(activeEntry.batchResult.evaluation.precision * 100).toFixed(2)}%
                      </div>
                    </div>
                    <div className="p-3 bg-slate-50 rounded-lg">
                      <div className="text-xs text-slate-500">Recall</div>
                      <div className="text-xl font-semibold font-mono tabular-nums text-slate-900">
                        {(activeEntry.batchResult.evaluation.recall * 100).toFixed(2)}%
                      </div>
                    </div>
                    <div className="p-3 bg-slate-50 rounded-lg">
                      <div className="text-xs text-slate-500">F1-Score</div>
                      <div className="text-xl font-semibold font-mono tabular-nums text-slate-900">
                        {(activeEntry.batchResult.evaluation.f1 * 100).toFixed(2)}%
                      </div>
                    </div>
                  </div>
                </div>

                <div className="lg:col-span-6">
                  <ConfusionMatrixGrid
                    title="Batch Confusion Matrix"
                    matrix={activeEntry.batchResult.evaluation.confusion_matrix}
                  />
                </div>
              </div>
            )}

            {/* Batch Flows Table */}
            <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
              <div className="px-6 py-4 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="flex items-center gap-1 p-1 bg-slate-100 rounded-lg self-start">
                  {(['all', 'ATTACK', 'BENIGN'] as const).map((tab) => (
                    <button
                      key={tab}
                      type="button"
                      onClick={() => setVerdictFilter(tab)}
                      className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                        verdictFilter === tab
                          ? 'bg-white text-slate-900 shadow-sm'
                          : 'text-slate-600 hover:text-slate-900'
                      }`}
                    >
                      {tab === 'all' ? 'All Flows' : `${tab} Only`}
                    </button>
                  ))}
                </div>

                <div className="relative w-full sm:w-64">
                  <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input
                    type="text"
                    value={rowSearch}
                    onChange={(e) => setRowSearch(e.target.value)}
                    placeholder="Filter by port or row…"
                    className="w-full pl-9 pr-3 py-1.5 text-xs bg-slate-50 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600/20 focus:border-blue-600"
                  />
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 font-medium text-slate-500 border-b border-slate-200">
                    <tr>
                      <th className="py-3 px-4">Row</th>
                      <th className="py-3 px-4">Verdict</th>
                      <th className="py-3 px-4">Risk</th>
                      <th className="py-3 px-4 text-right">Attack Prob</th>
                      <th className="py-3 px-4 text-right">Dst Port</th>
                      <th className="py-3 px-4 text-right">Fwd Pkt Max</th>
                      <th className="py-3 px-4 text-right">Total Fwd Bytes</th>
                      {activeEntry.batchResult.evaluation && (
                        <th className="py-3 px-4">True Label</th>
                      )}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-200">
                    {filteredBatchRows.length === 0 ? (
                      <tr>
                        <td colSpan={8} className="py-8 text-center text-slate-500">
                          No rows match the current filter.
                        </td>
                      </tr>
                    ) : (
                      filteredBatchRows.map((row) => (
                        <tr key={row.row_index} className="hover:bg-slate-50">
                          <td className="py-2.5 px-4 font-mono tabular-nums text-slate-500">
                            #{row.row_index}
                          </td>
                          <td className="py-2.5 px-4">
                            <span
                              className={`inline-flex items-center gap-1 font-mono font-semibold ${
                                row.prediction === 'ATTACK' ? 'text-red-700' : 'text-emerald-700'
                              }`}
                            >
                              {row.prediction === 'ATTACK' ? (
                                <AlertTriangle className="w-3.5 h-3.5" />
                              ) : (
                                <CheckCircle2 className="w-3.5 h-3.5" />
                              )}
                              {row.prediction}
                            </span>
                          </td>
                          <td className="py-2.5 px-4 text-slate-700">{row.risk_level}</td>
                          <td className="py-2.5 px-4 text-right font-mono tabular-nums text-slate-900">
                            {(row.attack_probability * 100).toFixed(2)}%
                          </td>
                          <td className="py-2.5 px-4 text-right font-mono tabular-nums text-slate-700">
                            {row.destination_port}
                          </td>
                          <td className="py-2.5 px-4 text-right font-mono tabular-nums text-slate-700">
                            {row.fwd_pkt_len_max.toLocaleString()}
                          </td>
                          <td className="py-2.5 px-4 text-right font-mono tabular-nums text-slate-700">
                            {row.total_len_fwd_pkts.toLocaleString()}
                          </td>
                          {activeEntry.batchResult?.evaluation && (
                            <td className="py-2.5 px-4 font-medium text-slate-700">
                              {row.true_label}{' '}
                              <span className={row.is_correct ? 'text-emerald-700' : 'text-red-700'}>
                                ({row.is_correct ? 'Match' : 'Miss'})
                              </span>
                            </td>
                          )}
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Prediction History Sidebar */}
      <aside className="lg:col-span-3 bg-white border border-slate-200 rounded-xl overflow-hidden">
        <div className="px-4 py-3.5 border-b border-slate-200 flex items-center justify-between">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
            <History className="w-4 h-4 text-slate-500" />
            <span>Prediction History</span>
          </div>
          {history.length > 0 && (
            <button
              type="button"
              onClick={onClearHistory}
              title="Clear history"
              className="text-slate-400 hover:text-red-600 transition-colors cursor-pointer"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          )}
        </div>

        <div className="divide-y divide-slate-200 max-h-[560px] overflow-y-auto">
          {history.map((item) => {
            const isActive = item.id === activeEntry.id;
            const hasAttack = item.attackCount > 0;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onSelectEntry(item.id)}
                className={`w-full text-left px-4 py-3 transition-colors cursor-pointer ${
                  isActive ? 'bg-blue-50/70' : 'hover:bg-slate-50'
                }`}
              >
                <div className="flex items-center justify-between gap-2 text-xs">
                  <span
                    className={`font-mono font-semibold ${
                      hasAttack ? 'text-red-700' : 'text-emerald-700'
                    }`}
                  >
                    {item.predictionLabel}
                  </span>
                  <span className="font-mono tabular-nums text-slate-400">
                    {new Date(item.timestamp).toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </span>
                </div>
                <div className="text-xs font-medium text-slate-800 truncate mt-1">
                  {item.label}
                </div>
                <div className="text-[11px] text-slate-500 font-mono tabular-nums mt-0.5">
                  {item.mode === 'batch'
                    ? `${item.rowCount.toLocaleString()} flows · ${item.attackCount} attacks`
                    : `Attack Prob: ${(item.attackProbability * 100).toFixed(2)}%`}
                </div>
              </button>
            );
          })}
        </div>
      </aside>
    </div>
  );
};
