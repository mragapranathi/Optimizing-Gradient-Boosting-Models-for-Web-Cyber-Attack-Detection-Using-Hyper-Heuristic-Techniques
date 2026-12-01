import React, { useEffect, useMemo, useState } from 'react';
import {
  AlertCircle,
  Download,
  FileSpreadsheet,
  Loader2,
  Play,
  RotateCcw,
  Search,
  Upload,
} from 'lucide-react';
import {
  getSampleCsvDownloadUrl,
  predictBatchCsv,
  predictSingleFlow,
} from '../lib/api';
import type {
  BatchPredictionResult,
  FeatureSchemaItem,
  SampleFlow,
  SinglePredictionResult,
} from '../types/nids';

interface AnalyzeViewProps {
  features: FeatureSchemaItem[];
  samples: SampleFlow[];
  onSinglePrediction: (
    result: SinglePredictionResult,
    label: string,
    inputFeatures: Record<string, number>
  ) => void;
  onBatchPrediction: (result: BatchPredictionResult) => void;
}

type AnalyzeMode = 'single' | 'batch';
type FeatureFilterGroup = 'top' | 'lengths' | 'iat' | 'flags' | 'all';

export const AnalyzeView: React.FC<AnalyzeViewProps> = ({
  features,
  samples,
  onSinglePrediction,
  onBatchPrediction,
}) => {
  const [mode, setMode] = useState<AnalyzeMode>('single');
  const [formValues, setFormValues] = useState<Record<string, string>>({});
  const [activeSampleId, setActiveSampleId] = useState<string>('');
  const [featureGroup, setFeatureGroup] = useState<FeatureFilterGroup>('top');
  const [searchQuery, setSearchQuery] = useState('');

  const [singleLoading, setSingleLoading] = useState(false);
  const [singleError, setSingleError] = useState<string | null>(null);

  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [batchLoading, setBatchLoading] = useState(false);
  const [batchError, setBatchError] = useState<string | null>(null);

  // Initialize form with first real sample flow (or training medians) once loaded
  useEffect(() => {
    if (features.length === 0) return;
    if (Object.keys(formValues).length > 0) return;

    if (samples.length > 0) {
      const first = samples[0];
      const next: Record<string, string> = {};
      for (const f of features) {
        const v = first.features[f.name] ?? f.median;
        next[f.name] = String(v);
      }
      setFormValues(next);
      setActiveSampleId(first.id);
    } else {
      const next: Record<string, string> = {};
      for (const f of features) {
        next[f.name] = String(f.median);
      }
      setFormValues(next);
    }
  }, [features, samples, formValues]);

  const sortedByImportance = useMemo(() => {
    return [...features].sort((a, b) => b.importance - a.importance);
  }, [features]);

  const displayedFeatures = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (q) {
      return features.filter((f) => f.name.toLowerCase().includes(q));
    }
    if (featureGroup === 'top') {
      return sortedByImportance.slice(0, 16);
    }
    if (featureGroup === 'lengths') {
      return features.filter((f) =>
        /length|packet|bytes|segment|size|bulk|subflow/i.test(f.name)
      );
    }
    if (featureGroup === 'iat') {
      return features.filter((f) => /iat|duration|active|idle|\/s/i.test(f.name));
    }
    if (featureGroup === 'flags') {
      return features.filter((f) =>
        /flag|header|port|win|act_data|down\/up|min_seg/i.test(f.name)
      );
    }
    return features;
  }, [features, sortedByImportance, featureGroup, searchQuery]);

  const handleLoadSample = (sample: SampleFlow) => {
    const next: Record<string, string> = {};
    for (const f of features) {
      next[f.name] = String(sample.features[f.name] ?? f.median);
    }
    setFormValues(next);
    setActiveSampleId(sample.id);
    setSingleError(null);
  };

  const handleResetMedians = () => {
    const next: Record<string, string> = {};
    for (const f of features) {
      next[f.name] = String(f.median);
    }
    setFormValues(next);
    setActiveSampleId('');
    setSingleError(null);
  };

  const handleSingleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSingleError(null);

    const parsed: Record<string, number> = {};
    for (const f of features) {
      const raw = (formValues[f.name] ?? '').trim();
      if (raw === '') {
        setSingleError(`Feature "${f.name}" cannot be empty.`);
        return;
      }
      const num = Number(raw);
      if (!Number.isFinite(num)) {
        setSingleError(`Feature "${f.name}" must be a finite numeric value.`);
        return;
      }
      parsed[f.name] = num;
    }

    setSingleLoading(true);
    try {
      const result = await predictSingleFlow(parsed, false);
      const activeSample = samples.find((s) => s.id === activeSampleId);
      const label = activeSample
        ? `${activeSample.name} (True: ${activeSample.true_label})`
        : `Custom Flow (Port ${parsed['Destination Port'] ?? 0})`;
      onSinglePrediction(result, label, parsed);
    } catch (err) {
      setSingleError(err instanceof Error ? err.message : 'Prediction failed.');
    } finally {
      setSingleLoading(false);
    }
  };

  const handleBatchSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBatchError(null);

    if (!selectedFile) {
      setBatchError('Please select a CICIDS-2017 CSV file before running batch analysis.');
      return;
    }
    if (!selectedFile.name.toLowerCase().endsWith('.csv')) {
      setBatchError('Unsupported file format. Please upload a .csv file.');
      return;
    }

    setBatchLoading(true);
    try {
      const result = await predictBatchCsv(selectedFile);
      onBatchPrediction(result);
    } catch (err) {
      setBatchError(err instanceof Error ? err.message : 'Batch CSV prediction failed.');
    } finally {
      setBatchLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Page Header & Segmented Mode Switch */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white border border-slate-200 rounded-xl p-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Network Traffic Analyzer</h1>
          <p className="text-sm text-slate-600 mt-1">
            Score single 78-feature network flow vectors or upload CICIDS-2017 CSV exports for batch inspection.
          </p>
        </div>

        <div className="flex items-center gap-1 p-1 bg-slate-100 rounded-lg self-start md:self-auto shrink-0">
          <button
            type="button"
            onClick={() => setMode('single')}
            className={`px-4 py-2 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
              mode === 'single'
                ? 'bg-white text-slate-900 shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Single Flow Inspector
          </button>
          <button
            type="button"
            onClick={() => setMode('batch')}
            className={`px-4 py-2 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
              mode === 'batch'
                ? 'bg-white text-slate-900 shadow-sm'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Batch CSV Upload
          </button>
        </div>
      </div>

      {mode === 'single' ? (
        <form onSubmit={handleSingleSubmit} className="space-y-6">
          {/* Held-out Test Sample Presets */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <h2 className="text-sm font-semibold text-slate-900">
                  Load Held-Out CICIDS-2017 Test Flow
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Populate all 78 features with real records from the notebook’s 20% test split to verify model accuracy.
                </p>
              </div>
              <button
                type="button"
                onClick={handleResetMedians}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Reset to Medians</span>
              </button>
            </div>

            <div className="flex flex-wrap gap-2">
              {samples.map((sample) => {
                const isSelected = activeSampleId === sample.id;
                const isAttack = sample.true_target === 1;
                return (
                  <button
                    key={sample.id}
                    type="button"
                    onClick={() => handleLoadSample(sample)}
                    className={`px-3 py-1.5 text-xs font-medium rounded-lg border transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                      isSelected
                        ? 'bg-blue-700 border-blue-700 text-white'
                        : 'bg-slate-50 border-slate-200 text-slate-700 hover:bg-slate-100'
                    }`}
                  >
                    {sample.true_label} · #{sample.id.replace('cicids_test_', '')}
                    <span className={`ml-1.5 font-mono ${isSelected ? 'text-blue-100' : isAttack ? 'text-red-600' : 'text-emerald-700'}`}>
                      ({isAttack ? 'ATTACK' : 'BENIGN'})
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* 78-Feature Input Grid */}
          <div className="bg-white border border-slate-200 rounded-xl p-6 space-y-5">
            <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-slate-200">
              <div className="flex flex-wrap items-center gap-1 p-1 bg-slate-100 rounded-lg">
                {(
                  [
                    ['top', 'Top 16 Drivers'],
                    ['lengths', 'Packet Lengths'],
                    ['iat', 'Flow Timing & Rates'],
                    ['flags', 'Flags & Headers'],
                    ['all', `All ${features.length} Features`],
                  ] as const
                ).map(([key, label]) => (
                  <button
                    key={key}
                    type="button"
                    onClick={() => {
                      setFeatureGroup(key);
                      setSearchQuery('');
                    }}
                    className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                      featureGroup === key && !searchQuery
                        ? 'bg-white text-slate-900 shadow-sm'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </div>

              <div className="relative w-full lg:w-72">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Filter 78 features by name…"
                  className="w-full pl-9 pr-3 py-2 text-xs bg-slate-50 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600/20 focus:border-blue-600"
                />
              </div>
            </div>

            {displayedFeatures.length === 0 ? (
              <div className="py-10 text-center text-sm text-slate-500">
                No features match "{searchQuery}". Clear search to view all 78 features.
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                {displayedFeatures.map((feat) => {
                  const val = formValues[feat.name] ?? '';
                  return (
                    <div key={feat.name} className="space-y-1.5">
                      <div className="flex items-center justify-between gap-2">
                        <label
                          htmlFor={`feat-${feat.name}`}
                          className="text-xs font-medium text-slate-700 truncate"
                          title={feat.name}
                        >
                          {feat.name}
                        </label>
                        {feat.importance >= 0.005 && (
                          <span className="text-[11px] font-mono tabular-nums text-blue-700 shrink-0">
                            {(feat.importance * 100).toFixed(1)}%
                          </span>
                        )}
                      </div>
                      <input
                        id={`feat-${feat.name}`}
                        type="number"
                        step="any"
                        value={val}
                        onChange={(e) => {
                          setFormValues((prev) => ({
                            ...prev,
                            [feat.name]: e.target.value,
                          }));
                          setActiveSampleId('');
                        }}
                        className="w-full px-3 py-2 text-xs font-mono tabular-nums bg-white border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-600/20 focus:border-blue-600"
                      />
                      <div className="text-[11px] font-mono tabular-nums text-slate-400">
                        Med: {feat.median.toLocaleString(undefined, { maximumFractionDigits: 2 })}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}

            {singleError && (
              <div
                role="alert"
                className="flex items-start gap-2.5 p-3.5 bg-red-50 border border-red-200 rounded-lg text-xs text-red-800"
              >
                <AlertCircle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
                <span>{singleError}</span>
              </div>
            )}

            <div className="pt-4 border-t border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="text-xs text-slate-500">
                All {features.length} features are submitted to the FastAPI <span className="font-mono">/api/predict</span> endpoint.
              </div>
              <button
                type="submit"
                disabled={singleLoading || features.length === 0}
                className="inline-flex items-center justify-center gap-2 px-6 py-2.5 bg-blue-700 hover:bg-blue-800 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
              >
                {singleLoading ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span>Running XGBoost Inference…</span>
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4" />
                    <span>Run Intrusion Prediction</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </form>
      ) : (
        <form onSubmit={handleBatchSubmit} className="bg-white border border-slate-200 rounded-xl p-6 space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h2 className="text-base font-semibold text-slate-900">
                Batch CICIDS-2017 CSV Inspection
              </h2>
              <p className="text-xs text-slate-500 mt-1">
                Upload a CSV file containing the 78 CICIDS-2017 network flow columns (up to 50,000 rows per file). If a <span className="font-mono">Label</span> column is included, evaluation metrics and a confusion matrix are computed automatically.
              </p>
            </div>

            <a
              href={getSampleCsvDownloadUrl()}
              download="cicids2017_sample_flows.csv"
              className="inline-flex items-center gap-2 px-4 py-2 text-xs font-medium text-slate-700 bg-white border border-slate-300 hover:bg-slate-50 rounded-lg transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Download Sample Test CSV</span>
            </a>
          </div>

          <div
            onDragOver={(e) => {
              e.preventDefault();
              setDragActive(true);
            }}
            onDragLeave={() => setDragActive(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDragActive(false);
              const file = e.dataTransfer.files?.[0];
              if (file) {
                setSelectedFile(file);
                setBatchError(null);
              }
            }}
            className={`border-2 border-dashed rounded-xl p-10 text-center transition-colors ${
              dragActive
                ? 'border-blue-600 bg-blue-50/50'
                : 'border-slate-300 bg-slate-50/60 hover:border-slate-400'
            }`}
          >
            <input
              id="csv-upload"
              type="file"
              accept=".csv"
              className="hidden"
              onChange={(e) => {
                const file = e.target.files?.[0] ?? null;
                setSelectedFile(file);
                setBatchError(null);
              }}
            />
            <label htmlFor="csv-upload" className="cursor-pointer flex flex-col items-center">
              <div className="w-11 h-11 rounded-lg bg-white border border-slate-200 flex items-center justify-center mb-3">
                {selectedFile ? (
                  <FileSpreadsheet className="w-5 h-5 text-blue-700" />
                ) : (
                  <Upload className="w-5 h-5 text-slate-500" />
                )}
              </div>
              {selectedFile ? (
                <>
                  <span className="text-sm font-semibold text-slate-900">{selectedFile.name}</span>
                  <span className="text-xs text-slate-500 font-mono tabular-nums mt-1">
                    {(selectedFile.size / 1024).toFixed(1)} KB · Click to change file
                  </span>
                </>
              ) : (
                <>
                  <span className="text-sm font-medium text-slate-900">
                    Drop CICIDS-2017 CSV file here or click to browse
                  </span>
                  <span className="text-xs text-slate-500 mt-1">
                    Supports UTF-8 and Latin-1 encoded ISCX flow captures (.csv)
                  </span>
                </>
              )}
            </label>
          </div>

          {batchError && (
            <div
              role="alert"
              className="flex items-start gap-2.5 p-3.5 bg-red-50 border border-red-200 rounded-lg text-xs text-red-800"
            >
              <AlertCircle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
              <span>{batchError}</span>
            </div>
          )}

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-2">
            <div className="text-xs text-slate-500">
              Applies notebook cleaning: column whitespace strip, <span className="font-mono">inf → NaN</span> dropna, and exact feature alignment.
            </div>
            <button
              type="submit"
              disabled={batchLoading || !selectedFile}
              className="inline-flex items-center justify-center gap-2 px-6 py-2.5 bg-blue-700 hover:bg-blue-800 disabled:opacity-50 text-white text-sm font-medium rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
            >
              {batchLoading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Analyzing Flows…</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4" />
                  <span>Analyze CSV Batch</span>
                </>
              )}
            </button>
          </div>
        </form>
      )}
    </div>
  );
};
