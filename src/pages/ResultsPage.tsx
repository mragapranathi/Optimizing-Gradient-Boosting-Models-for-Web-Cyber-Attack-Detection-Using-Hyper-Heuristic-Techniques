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
import { ClassProbabilityChart } from '../charts/NidsCharts';
import type { NavPage, PredictionHistoryEntry } from '../types/nids';

interface ResultsPageProps {
  history: PredictionHistoryEntry[];
  activeEntryId: string | null;
  onSelectEntry: (id: string) => void;
  onClearHistory: () => void;
  onNavigate: (page: NavPage) => void;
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

export const ResultsPage: React.FC<ResultsPageProps> = ({
  history,
  activeEntryId,
  onSelectEntry,
  onClearHistory,
  onNavigate,
}) => {
  const [statusFilter, setStatusFilter] = useState<'all' | 'ATTACK' | 'BENIGN'>('all');
  const [rowSearch, setRowSearch] = useState('');

  const activeEntry = history.find((h) => h.id === activeEntryId) ?? history[0] ?? null;

  const filteredBatchRows = useMemo(() => {
    if (!activeEntry?.batchResult) return [];
    const q = rowSearch.trim().toLowerCase();
    return activeEntry.batchResult.results.filter((row) => {
      if (statusFilter !== 'all' && row.status !== statusFilter) return false;
      if (q) {
        const hay = `${row.row_index} ${row.predicted_class} ${row.destination_port} ${row.true_label ?? ''}`.toLowerCase();
        return hay.includes(q);
      }
      return true;
    });
  }, [activeEntry, statusFilter, rowSearch]);

  const handleDownloadCsv = () => {
    if (!activeEntry) return;
    if (activeEntry.batchResult) {
      const headers = [
        'row_index',
        'status',
        'predicted_class',
        'confidence',
        'attack_probability',
        'benign_probability',
        'destination_port',
        'flow_duration',
        'total_fwd_packets',
        'fwd_pkt_len_max',
        'true_label',
        'is_correct',
      ];
      const lines = [headers.join(',')];
      for (const r of activeEntry.batchResult.results) {
        lines.push(
          [
            r.row_index,
            r.status,
            `"${r.predicted_class}"`,
            r.confidence.toFixed(6),
            r.attack_probability.toFixed(6),
            r.benign_probability.toFixed(6),
            r.destination_port,
            r.flow_duration,
            r.total_fwd_packets,
            r.fwd_pkt_len_max,
            r.true_label ? `"${r.true_label}"` : '',
            r.is_correct !== undefined ? r.is_correct : '',
          ].join(',')
        );
      }
      downloadBlob(lines.join('\n'), `cybersentinel_batch_${activeEntry.id}.csv`, 'text/csv');
    } else if (activeEntry.singleResult) {
      const r = activeEntry.singleResult;
      const lines = [
        'class_name,is_attack,probability',
        ...r.class_probabilities.map(
          (c) => `"${c.class_name}",${c.is_attack},${c.probability.toFixed(6)}`
        ),
      ];
      downloadBlob(lines.join('\n'), `cybersentinel_single_${activeEntry.id}.csv`, 'text/csv');
    }
  };

  if (!activeEntry) {
    return (
      <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-12 text-center space-y-4">
        <FileText className="w-10 h-10 text-slate-500 mx-auto" />
        <h2 className="text-lg font-semibold text-slate-100">No Prediction Results Yet</h2>
        <p className="text-sm text-slate-400 max-w-md mx-auto">
          Classify a manual flow vector or upload a CICIDS2017 CSV file to inspect predicted attack categories and multiclass probabilities.
        </p>
        <button
          type="button"
          onClick={() => onNavigate('detect')}
          className="inline-flex items-center gap-2 px-5 py-2.5 bg-cyan-500 hover:bg-cyan-400 text-slate-950 text-sm font-semibold rounded-lg transition-colors cursor-pointer"
        >
          Open Network Traffic Detection
        </button>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
      <div className="lg:col-span-9 space-y-6">
        {/* Header Bar */}
        <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="min-w-0">
            <div className="text-xs text-slate-400 flex flex-wrap items-center gap-2">
              <span>{activeEntry.mode === 'batch' ? 'Batch CSV Report' : 'Single Flow Classification'}</span>
              <span aria-hidden="true">·</span>
              <span className="text-cyan-400">{activeEntry.modelUsed}</span>
              <span aria-hidden="true">·</span>
              <span className="font-mono">{new Date(activeEntry.timestamp).toLocaleString()}</span>
            </div>
            <h1 className="text-xl font-bold text-slate-50 mt-1 truncate">{activeEntry.label}</h1>
          </div>

          <button
            type="button"
            onClick={handleDownloadCsv}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium text-cyan-300 bg-slate-900 border border-slate-700 hover:bg-slate-800 rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download CSV Report</span>
          </button>
        </div>

        {/* Single Flow Results */}
        {activeEntry.singleResult && (
          <>
            <div
              className={`border rounded-xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-6 ${
                activeEntry.singleResult.is_attack
                  ? 'bg-red-950/35 border-red-800/70'
                  : 'bg-emerald-950/35 border-emerald-800/70'
              }`}
            >
              <div className="flex items-start gap-4">
                {activeEntry.singleResult.is_attack ? (
                  <ShieldAlert className="w-9 h-9 text-red-400 shrink-0 mt-0.5" />
                ) : (
                  <CheckCircle2 className="w-9 h-9 text-emerald-400 shrink-0 mt-0.5" />
                )}
                <div>
                  <div className="text-xs font-medium text-slate-400">
                    Status: <span className={activeEntry.singleResult.is_attack ? 'text-red-400 font-semibold' : 'text-emerald-400 font-semibold'}>{activeEntry.singleResult.status}</span>
                  </div>
                  <div className="text-2xl font-bold text-slate-50 mt-0.5">
                    {activeEntry.singleResult.predicted_class}
                  </div>
                  <div className="text-xs text-slate-400 mt-1">
                    Model: {activeEntry.singleResult.model_used}
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-6 shrink-0">
                <div>
                  <div className="text-xs text-slate-400">Predicted Confidence</div>
                  <div className="text-xl font-semibold font-mono tabular-nums text-slate-50">
                    {(activeEntry.singleResult.confidence * 100).toFixed(2)}%
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-400">Total Attack Prob</div>
                  <div className="text-xl font-semibold font-mono tabular-nums text-red-400">
                    {(activeEntry.singleResult.attack_probability * 100).toFixed(2)}%
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-400">Benign Prob</div>
                  <div className="text-xl font-semibold font-mono tabular-nums text-emerald-400">
                    {(activeEntry.singleResult.benign_probability * 100).toFixed(2)}%
                  </div>
                </div>
              </div>
            </div>

            {/* Input Traffic Summary */}
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
              {Object.entries(activeEntry.singleResult.input_summary).map(([k, v]) => (
                <div key={k} className="bg-[#0F172A] border border-slate-800 rounded-lg p-3.5">
                  <div className="text-[11px] text-slate-400 truncate" title={k}>{k}</div>
                  <div className="text-sm font-mono font-semibold tabular-nums text-slate-100 mt-1">
                    {Number(v).toLocaleString(undefined, { maximumFractionDigits: 2 })}
                  </div>
                </div>
              ))}
            </div>

            {/* Multiclass Class Probabilities (Recharts + Full 15-class Table) */}
            <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
              <div className="xl:col-span-7 bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-3">
                <h2 className="text-base font-semibold text-slate-100">
                  Top Multiclass Class Probabilities
                </h2>
                <p className="text-xs text-slate-400">
                  Genuine softmax distribution returned by the 15-class XGBoost classifier.
                </p>
                <ClassProbabilityChart probabilities={activeEntry.singleResult.class_probabilities} />
              </div>

              <div className="xl:col-span-5 bg-[#0F172A] border border-slate-800 rounded-xl overflow-hidden">
                <div className="px-5 py-4 border-b border-slate-800">
                  <h2 className="text-base font-semibold text-slate-100">
                    All 15 Class Probabilities
                  </h2>
                </div>
                <div className="max-h-80 overflow-y-auto divide-y divide-slate-800/80 text-xs">
                  {activeEntry.singleResult.class_probabilities.map((cp) => (
                    <div key={cp.class_name} className="px-5 py-2.5 flex items-center justify-between gap-2">
                      <span className="font-medium text-slate-200 truncate">{cp.class_name}</span>
                      <span
                        className={`font-mono tabular-nums font-semibold ${
                          cp.probability >= 0.1
                            ? cp.is_attack
                              ? 'text-red-400'
                              : 'text-emerald-400'
                            : 'text-slate-500'
                        }`}
                      >
                        {(cp.probability * 100).toFixed(3)}%
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </>
        )}

        {/* Batch CSV Results */}
        {activeEntry.batchResult && (
          <>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-5">
                <div className="text-xs text-slate-400">Valid Flows</div>
                <div className="mt-1.5 text-2xl font-bold font-mono tabular-nums text-slate-50">
                  {activeEntry.batchResult.summary.valid_rows.toLocaleString()}
                </div>
                <div className="text-xs text-slate-500 mt-0.5">
                  {activeEntry.batchResult.summary.dropped_invalid_rows} invalid dropped
                </div>
              </div>
              <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-5">
                <div className="text-xs text-slate-400">BENIGN Flows</div>
                <div className="mt-1.5 text-2xl font-bold font-mono tabular-nums text-emerald-400">
                  {activeEntry.batchResult.summary.benign_count.toLocaleString()}
                </div>
                <div className="text-xs text-slate-500 mt-0.5">Normal traffic</div>
              </div>
              <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-5">
                <div className="text-xs text-slate-400">ATTACK Flows</div>
                <div className="mt-1.5 text-2xl font-bold font-mono tabular-nums text-red-400">
                  {activeEntry.batchResult.summary.attack_count.toLocaleString()}
                </div>
                <div className="text-xs text-slate-500 mt-0.5">
                  {(activeEntry.batchResult.summary.attack_rate * 100).toFixed(2)}% of batch
                </div>
              </div>
              <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-5">
                <div className="text-xs text-slate-400">Detected Categories</div>
                <div className="mt-1.5 text-2xl font-bold font-mono tabular-nums text-cyan-300">
                  {Object.keys(activeEntry.batchResult.summary.category_counts).length}
                </div>
                <div className="text-xs text-slate-500 mt-0.5">Distinct classes predicted</div>
              </div>
            </div>

            {/* Category Breakdown & Optional Ground Truth Accuracy */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
              <div className="lg:col-span-6 bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-3">
                <h2 className="text-base font-semibold text-slate-100">Predicted Category Counts</h2>
                <div className="divide-y divide-slate-800/80 text-xs">
                  {Object.entries(activeEntry.batchResult.summary.category_counts)
                    .sort((a, b) => b[1] - a[1])
                    .map(([cls, count]) => (
                      <div key={cls} className="py-2 flex items-center justify-between">
                        <span className="font-medium text-slate-200">{cls}</span>
                        <span
                          className={`font-mono font-semibold tabular-nums ${
                            cls === 'BENIGN' ? 'text-emerald-400' : 'text-red-400'
                          }`}
                        >
                          {count.toLocaleString()}
                        </span>
                      </div>
                    ))}
                </div>
              </div>

              {activeEntry.batchResult.evaluation && (
                <div className="lg:col-span-6 bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-4">
                  <h2 className="text-base font-semibold text-slate-100">
                    Ground-Truth Batch Accuracy
                  </h2>
                  <div className="grid grid-cols-2 gap-3">
                    <div className="p-3.5 bg-slate-900 border border-slate-800 rounded-lg">
                      <div className="text-xs text-slate-400">Accuracy</div>
                      <div className="text-xl font-bold font-mono tabular-nums text-cyan-300 mt-1">
                        {(activeEntry.batchResult.evaluation.accuracy * 100).toFixed(2)}%
                      </div>
                    </div>
                    <div className="p-3.5 bg-slate-900 border border-slate-800 rounded-lg">
                      <div className="text-xs text-slate-400">Macro F1</div>
                      <div className="text-xl font-bold font-mono tabular-nums text-cyan-300 mt-1">
                        {(activeEntry.batchResult.evaluation.macro_f1 * 100).toFixed(2)}%
                      </div>
                    </div>
                    <div className="p-3.5 bg-slate-900 border border-slate-800 rounded-lg">
                      <div className="text-xs text-slate-400">Macro Precision</div>
                      <div className="text-xl font-bold font-mono tabular-nums text-slate-100 mt-1">
                        {(activeEntry.batchResult.evaluation.precision_macro * 100).toFixed(2)}%
                      </div>
                    </div>
                    <div className="p-3.5 bg-slate-900 border border-slate-800 rounded-lg">
                      <div className="text-xs text-slate-400">Macro Recall</div>
                      <div className="text-xl font-bold font-mono tabular-nums text-slate-100 mt-1">
                        {(activeEntry.batchResult.evaluation.recall_macro * 100).toFixed(2)}%
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Batch Table */}
            <div className="bg-[#0F172A] border border-slate-800 rounded-xl overflow-hidden">
              <div className="px-6 py-4 border-b border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div className="flex items-center gap-1 p-1 bg-slate-900 border border-slate-800 rounded-lg self-start">
                  {(['all', 'ATTACK', 'BENIGN'] as const).map((tab) => (
                    <button
                      key={tab}
                      type="button"
                      onClick={() => setStatusFilter(tab)}
                      className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                        statusFilter === tab
                          ? 'bg-slate-800 text-cyan-300'
                          : 'text-slate-400 hover:text-slate-200'
                      }`}
                    >
                      {tab === 'all' ? 'All Flows' : `${tab} Only`}
                    </button>
                  ))}
                </div>

                <div className="relative w-full sm:w-64">
                  <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input
                    type="text"
                    value={rowSearch}
                    onChange={(e) => setRowSearch(e.target.value)}
                    placeholder="Filter by class or port…"
                    className="w-full pl-9 pr-3 py-1.5 text-xs bg-slate-900 border border-slate-700 text-slate-100 placeholder:text-slate-500 rounded-lg focus:outline-none focus:border-cyan-500"
                  />
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-900/70 text-slate-400 border-b border-slate-800">
                    <tr>
                      <th className="py-3 px-4">Row</th>
                      <th className="py-3 px-4">Status</th>
                      <th className="py-3 px-4">Predicted Category</th>
                      <th className="py-3 px-4 text-right">Confidence</th>
                      <th className="py-3 px-4 text-right">Dst Port</th>
                      <th className="py-3 px-4 text-right">Fwd Pkts</th>
                      {activeEntry.batchResult.evaluation && (
                        <th className="py-3 px-4">True Label</th>
                      )}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/80">
                    {filteredBatchRows.map((row) => (
                      <tr key={row.row_index} className="hover:bg-slate-800/40">
                        <td className="py-2.5 px-4 font-mono tabular-nums text-slate-500">
                          #{row.row_index}
                        </td>
                        <td className="py-2.5 px-4">
                          <span
                            className={`inline-flex items-center gap-1 font-mono font-semibold ${
                              row.is_attack ? 'text-red-400' : 'text-emerald-400'
                            }`}
                          >
                            {row.is_attack ? (
                              <AlertTriangle className="w-3.5 h-3.5" />
                            ) : (
                              <CheckCircle2 className="w-3.5 h-3.5" />
                            )}
                            {row.status}
                          </span>
                        </td>
                        <td className="py-2.5 px-4 font-medium text-slate-100">
                          {row.predicted_class}
                        </td>
                        <td className="py-2.5 px-4 text-right font-mono tabular-nums text-slate-200">
                          {(row.confidence * 100).toFixed(2)}%
                        </td>
                        <td className="py-2.5 px-4 text-right font-mono tabular-nums text-slate-400">
                          {row.destination_port}
                        </td>
                        <td className="py-2.5 px-4 text-right font-mono tabular-nums text-slate-400">
                          {row.total_fwd_packets}
                        </td>
                        {activeEntry.batchResult?.evaluation && (
                          <td className="py-2.5 px-4 text-slate-300">
                            {row.true_label}{' '}
                            <span className={row.is_correct ? 'text-emerald-400' : 'text-red-400'}>
                              ({row.is_correct ? 'Match' : 'Miss'})
                            </span>
                          </td>
                        )}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Prediction History Sidebar */}
      <aside className="lg:col-span-3 bg-[#0F172A] border border-slate-800 rounded-xl overflow-hidden">
        <div className="px-4 py-3.5 border-b border-slate-800 flex items-center justify-between">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
            <History className="w-4 h-4 text-cyan-400" />
            <span>Prediction History</span>
          </div>
          {history.length > 0 && (
            <button
              type="button"
              onClick={onClearHistory}
              title="Clear history"
              className="text-slate-500 hover:text-red-400 transition-colors cursor-pointer"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          )}
        </div>

        <div className="divide-y divide-slate-800 max-h-[560px] overflow-y-auto">
          {history.map((item) => {
            const active = item.id === activeEntry.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onSelectEntry(item.id)}
                className={`w-full text-left px-4 py-3 transition-colors cursor-pointer ${
                  active ? 'bg-slate-800/80' : 'hover:bg-slate-900'
                }`}
              >
                <div className="flex items-center justify-between gap-2 text-xs">
                  <span
                    className={`font-mono font-semibold truncate ${
                      item.isAttack ? 'text-red-400' : 'text-emerald-400'
                    }`}
                  >
                    {item.predictedClass}
                  </span>
                  <span className="font-mono tabular-nums text-slate-500 shrink-0">
                    {new Date(item.timestamp).toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </span>
                </div>
                <div className="text-xs text-slate-300 truncate mt-1">{item.label}</div>
                <div className="text-[11px] font-mono tabular-nums text-slate-500 mt-0.5">
                  {item.mode === 'batch'
                    ? `${item.rowCount.toLocaleString()} flows · ${item.attackCount} attacks`
                    : `Confidence: ${(item.confidence * 100).toFixed(2)}%`}
                </div>
              </button>
            );
          })}
        </div>
      </aside>
    </div>
  );
};
