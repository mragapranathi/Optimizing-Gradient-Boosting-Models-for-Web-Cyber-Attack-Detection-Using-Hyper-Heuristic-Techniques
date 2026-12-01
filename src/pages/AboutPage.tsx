import React from 'react';
import { AlertTriangle } from 'lucide-react';

export const AboutPage: React.FC = () => {
  return (
    <div className="space-y-6 max-w-4xl">
      <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-3">
        <h1 className="text-2xl font-bold text-slate-50">
          About CyberSentinel IDS
        </h1>
        <p className="text-sm text-slate-300 leading-relaxed">
          CyberSentinel IDS is an intelligent multiclass Network Intrusion Detection System built on the
          Canadian Institute for Cybersecurity <span className="font-mono text-cyan-300">CICIDS2017</span> dataset,
          combining gradient-boosted decision trees (XGBoost) with Hyper-Heuristic Optimization to detect
          BENIGN traffic and 14 distinct cyberattack categories.
        </p>
      </div>

      {/* Security & Prototype Disclaimer */}
      <div className="bg-amber-950/30 border border-amber-800/60 rounded-xl p-5 flex items-start gap-3">
        <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
        <div className="text-xs sm:text-sm text-amber-100/90 leading-relaxed">
          <strong className="text-amber-300">Scope & Operational Note:</strong> This application is an
          ML-based intrusion detection prototype operating on manual flow feature inputs and uploaded CICIDS2017 CSV exports.
          Manual entry or batch CSV classification is not equivalent to live network packet capture or inline firewall enforcement.
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-2.5">
          <h2 className="text-base font-semibold text-cyan-300">Problem Statement & Objective</h2>
          <p className="text-sm text-slate-300 leading-relaxed">
            Modern enterprise networks face diverse threats—volumetric DDoS floods, stealthy slow-rate DoS,
            brute-force credential attacks, web exploitation (XSS, SQL Injection), port scanning, and botnets.
            Binary anomaly detectors cannot distinguish attack types, and high overall accuracy masks failure
            on rare minority attacks such as Heartbleed or SQL Injection. Our objective is to maximize multiclass
            <span className="font-semibold text-slate-100"> Macro F1-score</span> across all 15 traffic classes.
          </p>
        </div>

        <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-2.5">
          <h2 className="text-base font-semibold text-cyan-300">CICIDS2017 Dataset & Leakage Control</h2>
          <p className="text-sm text-slate-300 leading-relaxed">
            All 8 official CICIDS2017 ISCX CSV captures are ingested in memory-efficient chunks, sanitized
            (column whitespace strip, +/-Infinity to NaN removal, deduplication), and split into stratified
            60% Train / 20% Validation / 20% Test sets. VarianceThreshold feature selection and LabelEncoder are
            fit exclusively on training data, while 100% of minority attack samples are retained.
          </p>
        </div>

        <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-2.5">
          <h2 className="text-base font-semibold text-cyan-300">Multiclass XGBoost Classifier</h2>
          <p className="text-sm text-slate-300 leading-relaxed">
            Uses <span className="font-mono text-slate-200">XGBClassifier</span> with
            <span className="font-mono text-slate-200"> objective="multi:softprob"</span> and histogram tree binning
            (<span className="font-mono text-slate-200">tree_method="hist"</span>), paired with inverse-frequency
            balanced sample weights to amplify minority attack gradients during training.
          </p>
        </div>

        <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-2.5">
          <h2 className="text-base font-semibold text-cyan-300">H1–H4 Hyper-Heuristic Optimization</h2>
          <p className="text-sm text-slate-300 leading-relaxed">
            Preserves the 4-heuristic search framework from the source notebook and extends it across 9
            hyperparameters (<span className="font-mono text-xs">learning_rate, max_depth, n_estimators, subsample, colsample_bytree, min_child_weight, gamma, reg_alpha, reg_lambda</span>):
            H1 (Learning Rate & Regularization), H2 (Tree Complexity & Pruning), H3 (Stochastic Sampling),
            and H4 (Global Perturbation), optimizing Validation Macro F1 without touching test data.
          </p>
        </div>
      </div>

      <div className="bg-[#0F172A] border border-slate-800 rounded-xl p-6 space-y-3">
        <h2 className="text-base font-semibold text-slate-100">9-Step System Architecture</h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs text-slate-300">
          <div className="p-3.5 bg-slate-900 border border-slate-800 rounded-lg">
            <div className="font-mono font-semibold text-cyan-400">ML Pipeline (/ml)</div>
            <div className="mt-1">Modular preprocessing, baseline training, H1–H4 search, evaluation, and artifact export.</div>
          </div>
          <div className="p-3.5 bg-slate-900 border border-slate-800 rounded-lg">
            <div className="font-mono font-semibold text-cyan-400">FastAPI Service (/backend)</div>
            <div className="mt-1">Pre-loads saved joblib models on startup, validates inputs/CSVs, and serves REST + Swagger UI.</div>
          </div>
          <div className="p-3.5 bg-slate-900 border border-slate-800 rounded-lg">
            <div className="font-mono font-semibold text-cyan-400">SOC Dashboard (/src)</div>
            <div className="mt-1">React + Vite + Tailwind CSS + Recharts interface for traffic classification and model diagnostics.</div>
          </div>
        </div>
      </div>
    </div>
  );
};
