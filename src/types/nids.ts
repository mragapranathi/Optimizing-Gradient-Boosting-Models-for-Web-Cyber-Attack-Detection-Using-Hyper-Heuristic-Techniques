export type NavPage = 'dashboard' | 'detect' | 'results' | 'evaluation' | 'about';

export interface FeatureSchemaItem {
  name: string;
  min: number;
  max: number;
  mean: number;
  median: number;
  std: number;
  importance: number;
}

export interface SampleFlow {
  id: string;
  name: string;
  true_label: string;
  true_class_index: number;
  is_attack: boolean;
  expected_confidence: number;
  features: Record<string, number>;
}

export interface DashboardData {
  project_title: string;
  dataset_name: string;
  selected_model: string;
  supported_classes: string[];
  total_supported_categories: number;
  total_attack_categories: number;
  dataset: {
    source: string;
    official_url: string;
    raw_total_rows: number;
    cleaned_total_rows: number;
    working_total_rows: number;
    sampling_policy: string;
    raw_class_distribution: Record<string, number>;
    cleaned_class_distribution: Record<string, number>;
    working_class_distribution: Record<string, number>;
    num_classes: number;
    raw_feature_count: number;
    selected_feature_count: number;
    removed_constant_features: string[];
    split_counts: {
      train_rows: number;
      validation_rows: number;
      test_rows: number;
      search_subset_rows: number;
    };
  };
  traffic_distribution: {
    working: { benign: number; malicious: number };
    cleaned_corpus: { benign: number; malicious: number };
  };
  baseline_summary: {
    accuracy: number;
    macro_f1: number;
    weighted_f1: number;
    precision_macro: number;
    recall_macro: number;
    train_time_seconds: number;
  };
  optimized_summary: {
    accuracy: number;
    macro_f1: number;
    weighted_f1: number;
    precision_macro: number;
    recall_macro: number;
    train_time_seconds: number;
  };
}

export interface PerClassReportRow {
  class_name: string;
  precision: number;
  recall: number;
  f1_score: number;
  support: number;
}

export interface FullModelMetrics {
  accuracy: number;
  precision_macro: number;
  precision_weighted: number;
  recall_macro: number;
  recall_weighted: number;
  macro_f1: number;
  weighted_f1: number;
  log_loss: number;
  train_time_seconds: number;
  prediction_time_seconds: number;
  samples_per_second: number;
  confusion_matrix: number[][];
  per_class_report: PerClassReportRow[];
}

export interface ModelMetricsResponse {
  dataset: DashboardData['dataset'];
  class_names: string[];
  baseline: {
    params: Record<string, number>;
    metrics: FullModelMetrics;
  };
  optimized: {
    params: Record<string, number>;
    best_validation_macro_f1: number;
    metrics: FullModelMetrics;
  };
  top_features: Array<{ feature: string; importance: number }>;
}

export interface ModelComparisonResponse {
  summary_comparison: Array<{
    key: string;
    metric: string;
    baseline: number;
    optimized: number;
    delta: number;
  }>;
  per_class_comparison: Array<{
    class_name: string;
    support: number;
    baseline_f1: number;
    optimized_f1: number;
    f1_delta: number;
    baseline_recall: number;
    optimized_recall: number;
  }>;
  baseline_params: Record<string, number>;
  optimized_params: Record<string, number>;
}

export interface OptimizationResultsResponse {
  search_space: Record<string, number[]>;
  initial_validation_macro_f1: number;
  best_validation_macro_f1: number;
  best_params: Record<string, number>;
  history: Array<{
    iteration: number;
    heuristic: string;
    strategy: string;
    validation_macro_f1: number;
    best_so_far: number;
    is_best: boolean;
    eval_time_seconds: number;
    parameters: Record<string, number>;
  }>;
  heuristic_comparison: Array<{
    heuristic: string;
    strategy: string;
    runs: number;
    improvements: number;
    best_macro_f1: number;
    mean_macro_f1: number;
  }>;
}

export interface SinglePredictionResult {
  predicted_class: string;
  status: 'BENIGN' | 'ATTACK';
  is_attack: boolean;
  confidence: number;
  attack_probability: number;
  benign_probability: number;
  model_used: string;
  class_probabilities: Array<{
    class_name: string;
    probability: number;
    is_attack: boolean;
  }>;
  input_summary: Record<string, number>;
  key_signals: Array<{
    feature: string;
    value: number;
    training_median: number;
    importance: number;
    z_score: number;
  }>;
}

export interface BatchRowResult {
  row_index: number;
  predicted_class: string;
  status: 'BENIGN' | 'ATTACK';
  is_attack: boolean;
  confidence: number;
  attack_probability: number;
  benign_probability: number;
  destination_port: number;
  flow_duration: number;
  total_fwd_packets: number;
  fwd_pkt_len_max: number;
  true_label?: string;
  is_correct?: boolean;
}

export interface BatchPredictionResult {
  filename: string;
  model_used: string;
  summary: {
    total_raw_rows: number;
    valid_rows: number;
    dropped_invalid_rows: number;
    benign_count: number;
    attack_count: number;
    attack_rate: number;
    category_counts: Record<string, number>;
    truncated_preview: boolean;
    preview_count: number;
  };
  evaluation: {
    accuracy: number;
    precision_macro: number;
    recall_macro: number;
    macro_f1: number;
    weighted_f1: number;
    confusion_matrix: number[][];
  } | null;
  results: BatchRowResult[];
}

export interface PredictionHistoryEntry {
  id: string;
  timestamp: string;
  mode: 'single' | 'batch';
  label: string;
  predictedClass: string;
  isAttack: boolean;
  confidence: number;
  rowCount: number;
  attackCount: number;
  benignCount: number;
  modelUsed: string;
  singleResult?: SinglePredictionResult;
  batchResult?: BatchPredictionResult;
}
