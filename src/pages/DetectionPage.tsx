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
} from '../services/api';
import type {
  BatchPredictionResult,
  FeatureSchemaItem,
  SampleFlow,
  SinglePredictionResult,
} from '../types/nids';

interface DetectionPageProps {
  features: FeatureSchemaItem[];
  samples: SampleFlow[];
  onSinglePrediction: (
    result: SinglePredictionResult,
    label: string
  ) => void;
  onBatchPrediction: (result: BatchPredictionResult) => void;
}

type InputTab = 'manual' | 'csv';
type FeatureGroup = 'top' | 'lengths' | 'iat' | 'flags' | 'all';

export const DetectionPage: React.FC<DetectionPageProps> = ({
  features,
  samples,
  onSinglePrediction,
  onBatchPrediction,
}) => {
  const [tab, setTab] = useState<InputTab>('manual');
  const [modelType, setModelType] = useState<'optimized' | 'baseline'>('optimized');
  const [formValues, setFormValues] = useState<Record<string, string>>({});
  const [activeSampleId, setActiveSampleId] = useState<string>('');
  const [featureGroup, setFeatureGroup] = useState<FeatureGroup>('top');
  const [searchQuery, setSearchQuery] = useState('');

  const [singleLoading, setSingleLoading] = useState(false);
  const [singleError, setSingleError] = useState<string | null>(null);

  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [batchLoading, setBatchLoading] = useState(false);
  const [batchError, setBatchError] = useState<string | null>(null);

  useEffect(() => {
    if (features.length === 0 || Object.keys(formValues).length > 0) return;
    if (samples.length > 0) {
      const first = samples[0];
      const next: Record<string, string> = {};
      for (const f of features) {
        next[f.name] = String(first.features[f.name] ?? f.median);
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

  const sortedByImportance = useMemo(
    () => [...features].sort((a, b) => b.importance - a.importance),
    [features]
  );

  const displayedFeatures = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (q) {
      return features.filter((f) => f.name.toLowerCase().includes(q));
    }
    if (featureGroup === 'top') return sortedByImportance.slice(0, 16);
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

  const handleManualSubmit = async (e: React.FormEvent) => {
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
        setSingleError(`Feature "${f.name}" must be a valid finite number.`);
        return;
      }
      parsed[f.name] = num;
    }

    setSingleLoading(true);
    try {
      const result = await predictSingleFlow(parsed, modelType, false);
      const activeSample = samples.find((s) => s.id === activeSampleId);
      const label = activeSample
        ? `${activeSample.name} (True: ${activeSample.true_label})`
        : `Manual Flow (Dst Port ${parsed['Destination Port'] ?? 0})`;
      onSinglePrediction(result, label);
    } catch (err) {
      setSingleError(err instanceof Error ? err.message : 'Prediction request failed.');
    } finally {
      setSingleLoading(false);
    }
  };

  const handleBatchSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBatchError(null);

    if (!selectedFile) {
      setBatchError('Please select a CSV file before running batch classification.');
      return;
    }
    if (!selectedFile.name.toLowerCase().endsWith('.csv')) {
      setBatchError('Unsupported file format. Only .csv files are accepted.');
      return;
    }

    setBatchLoading(true);
    try {
      const result = await predictBatchCsv(selectedFile, modelType);
      onBatchPrediction(result);
    } catch (err) {
      setBatchError(err instanceof Error ? err.message : 'Batch CSV prediction failed.');
    } finally {
      setBatchLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header & Controls */}
      <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-50">Network Traffic Detection</h1>
          <p className="text-sm text-slate-400 mt-1">
            Classify individual network flows across BENIGN and 14 CICIDS2017 attack categories, or upload a CSV capture export.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {/* Model Selector */}
          <div className="flex items-center gap-1 p-1 bg-slate-900 border border-slate-800 rounded-lg">
            <button
              type="button"
              onClick={() => setModelType('optimized')}
              className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                modelType === 'optimized'
                  ? 'bg-cyan-500 text-slate-950 font-semibold'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Optimized XGBoost
            </button>
            <button
              type="button"
              onClick={() => setModelType('baseline')}
              className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                modelType === 'baseline'
                  ? 'bg-cyan-500 text-slate-950 font-semibold'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Baseline XGBoost
            </button>
          </div>

          {/* Input Mode Switch */}
          <div className="flex items-center gap-1 p-1 bg-slate-900 border border-slate-800 rounded-lg">
            <button
              type="button"
              onClick={() => setTab('manual')}
              className={`px-3.5 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                tab === 'manual'
                  ? 'bg-slate-800 text-cyan-300'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              Manual Flow Input
            </button>
            <button
              type="button"
              onClick={() => setTab('csv')}
              className={`px-3.5 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                tab === 'csv'
                  ? 'bg-slate-800 text-cyan-300'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              CSV File Upload
            </button>
          </div>
        </div>
      </div>

      {tab === 'manual' ? (
        <form onSubmit={handleManualSubmit} className="space-y-6">
          {/* 15-Class Held-Out Test Flow Presets */}
          <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <h2 className="text-sm font-semibold text-slate-100">
                  Load Held-Out CICIDS2017 Test Sample (All 15 Classes)
                </h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Populate all {features.length} trained feature fields in exact pipeline order using untouched test flows.
                </p>
              </div>
              <button
                type="button"
                onClick={handleResetMedians}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-300 bg-slate-900 border border-slate-700 hover:bg-slate-800 rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Reset to Medians</span>
              </button>
            </div>

            <div className="flex flex-wrap gap-2">
              {samples.map((sample) => {
                const selected = activeSampleId === sample.id;
                return (
                  <button
                    key={sample.id}
                    type="button"
                    onClick={() => handleLoadSample(sample)}
                    className={`px-3 py-1.5 text-xs font-medium rounded-lg border transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                      selected
                        ? 'bg-cyan-500 border-cyan-400 text-slate-950 font-semibold'
                        : 'bg-slate-900/90 border-slate-800 text-slate-300 hover:border-slate-600'
                    }`}
                  >
                    <span>{sample.true_label}</span>
                    <span
                      className={`ml-1.5 font-mono text-[11px] ${
                        selected
                          ? 'text-slate-900'
                          : sample.is_attack
                          ? 'text-red-400'
                          : 'text-emerald-400'
                      }`}
                    >
                      {sample.is_attack ? 'ATK' : 'BEN'}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Dynamic Feature Form */}
          <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-5">
            <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-slate-800">
              <div className="flex flex-wrap items-center gap-1 p-1 bg-slate-900 border border-slate-800 rounded-lg">
                {(
                  [
                    ['top', 'Top 16 Features'],
                    ['lengths', 'Packet Lengths'],
                    ['iat', 'Timing & Rates'],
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
                        ? 'bg-slate-800 text-cyan-300'
                        : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </div>

              <div className="relative w-full lg:w-72">
                <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search trained feature names…"
                  className="w-full pl-9 pr-3 py-2 text-xs bg-slate-900 border border-slate-700 text-slate-100 placeholder:text-slate-500 rounded-lg focus:outline-none focus:border-cyan-500"
                />
              </div>
            </div>

            {displayedFeatures.length === 0 ? (
              <div className="py-10 text-center text-sm text-slate-500">
                No features match "{searchQuery}".
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                {displayedFeatures.map((feat) => (
                  <div key={feat.name} className="space-y-1.5">
                    <div className="flex items-center justify-between gap-2">
                      <label
                        htmlFor={`feat-${feat.name}`}
                        className="text-xs font-medium text-slate-300 truncate"
                        title={feat.name}
                      >
                        {feat.name}
                      </label>
                      {feat.importance >= 0.005 && (
                        <span className="text-[11px] font-mono tabular-nums text-cyan-400 shrink-0">
                          {(feat.importance * 100).toFixed(1)}%
                        </span>
                      )}
                    </div>
                    <input
                      id={`feat-${feat.name}`}
                      type="number"
                      step="any"
                      value={formValues[feat.name] ?? ''}
                      onChange={(e) => {
                        setFormValues((prev) => ({
                          ...prev,
                          [feat.name]: e.target.value,
                        }));
                        setActiveSampleId('');
                      }}
                      className="w-full px-3 py-2 text-xs font-mono tabular-nums bg-slate-950 border border-slate-700 text-slate-100 rounded-lg focus:outline-none focus:border-cyan-500"
                    />
                    <div className="text-[11px] font-mono tabular-nums text-slate-500">
                      Med: {feat.median.toLocaleString(undefined, { maximumFractionDigits: 2 })}
                    </div>
                  </div>
                ))}
              </div>
            )}

            {singleError && (
              <div
                role="alert"
                className="flex items-start gap-2.5 p-3.5 bg-red-950/60 border border-red-800 rounded-lg text-xs text-red-200"
              >
                <AlertCircle className="w-4 h-4 text-red-400 shrink-0 mt-0.5" />
                <span>{singleError}</span>
              </div>
            )}

            <div className="pt-4 border-t border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="text-xs text-slate-400">
                Inference uses <span className="font-mono text-slate-200">{modelType === 'optimized' ? 'Optimized XGBoost' : 'Baseline XGBoost'}</span> across all {features.length} selected features.
              </div>
              <button
                type="submit"
                disabled={singleLoading || features.length === 0}
                className="inline-flex items-center justify-center gap-2 px-6 py-2.5 bg-cyan-500 hover:bg-cyan-400 disabled:opacity-50 text-slate-950 text-sm font-semibold rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
              >
                {singleLoading ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span>Classifying Traffic…</span>
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4" />
                    <span>Classify Network Flow</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </form>
      ) : (
        <form
          onSubmit={handleBatchSubmit}
          className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-6"
        >
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h2 className="text-base font-semibold text-slate-100">
                Batch CICIDS2017 CSV Classification
              </h2>
              <p className="text-xs text-slate-400 mt-1">
                Upload a CSV file (max 25 MB / 50,000 rows) containing CICIDS2017 flow columns. If a <span className="font-mono text-slate-300">Label</span> column is included, live multiclass evaluation metrics are computed automatically.
              </p>
            </div>
            <a
              href={getSampleCsvDownloadUrl()}
              download="cicids2017_15class_sample_flows.csv"
              className="inline-flex items-center gap-2 px-4 py-2 text-xs font-medium text-cyan-300 bg-slate-900 border border-slate-700 hover:bg-slate-800 rounded-lg transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Download 15-Class Sample CSV</span>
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
              const f = e.dataTransfer.files?.[0];
              if (f) {
                setSelectedFile(f);
                setBatchError(null);
              }
            }}
            className={`border-2 border-dashed rounded-xl p-10 text-center transition-colors ${
              dragActive
                ? 'border-cyan-400 bg-cyan-950/20'
                : 'border-slate-700 bg-slate-950/50 hover:border-slate-500'
            }`}
          >
            <input
              id="csv-upload"
              type="file"
              accept=".csv"
              className="hidden"
              onChange={(e) => {
                setSelectedFile(e.target.files?.[0] ?? null);
                setBatchError(null);
              }}
            />
            <label htmlFor="csv-upload" className="cursor-pointer flex flex-col items-center">
              <div className="w-12 h-12 rounded-lg bg-slate-900 border border-slate-700 flex items-center justify-center mb-3">
                {selectedFile ? (
                  <FileSpreadsheet className="w-5 h-5 text-cyan-400" />
                ) : (
                  <Upload className="w-5 h-5 text-slate-400" />
                )}
              </div>
              {selectedFile ? (
                <>
                  <span className="text-sm font-semibold text-slate-100">{selectedFile.name}</span>
                  <span className="text-xs text-slate-400 font-mono tabular-nums mt-1">
                    {(selectedFile.size / 1024).toFixed(1)} KB · Click to replace file
                  </span>
                </>
              ) : (
                <>
                  <span className="text-sm font-medium text-slate-200">
                    Drop CICIDS2017 CSV file here or click to browse
                  </span>
                  <span className="text-xs text-slate-500 mt-1">
                    Supports UTF-8 and Latin-1 encoded flow exports (.csv)
                  </span>
                </>
              )}
            </label>
          </div>

          {batchError && (
            <div
              role="alert"
              className="flex items-start gap-2.5 p-3.5 bg-red-950/60 border border-red-800 rounded-lg text-xs text-red-200"
            >
              <AlertCircle className="w-4 h-4 text-red-400 shrink-0 mt-0.5" />
              <span>{batchError}</span>
            </div>
          )}

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pt-2">
            <span className="text-xs text-slate-400">
              Validates column names, sanitizes +/-Infinity and NaN rows, and outputs downloadable CSV results.
            </span>
            <button
              type="submit"
              disabled={batchLoading || !selectedFile}
              className="inline-flex items-center justify-center gap-2 px-6 py-2.5 bg-cyan-500 hover:bg-cyan-400 disabled:opacity-50 text-slate-950 text-sm font-semibold rounded-lg transition-colors whitespace-nowrap shrink-0 cursor-pointer"
            >
              {batchLoading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Classifying Batch…</span>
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
