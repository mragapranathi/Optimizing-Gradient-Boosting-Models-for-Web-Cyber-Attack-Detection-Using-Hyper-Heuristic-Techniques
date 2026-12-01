import type {
  BatchPredictionResult,
  DashboardData,
  FeatureSchemaItem,
  ModelComparisonResponse,
  ModelMetricsResponse,
  OptimizationResultsResponse,
  SampleFlow,
  SinglePredictionResult,
} from '../types/nids';

const API_BASE =
  (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, '') || '';

async function parseJsonOrThrow<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let message = `Request failed with status ${res.status}`;
    try {
      const body = await res.json();
      if (body && typeof body.detail === 'string') {
        message = body.detail;
      }
    } catch {
      // Ignore parse error
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

export async function fetchDashboard(): Promise<DashboardData> {
  const res = await fetch(`${API_BASE}/api/dashboard`);
  return parseJsonOrThrow<DashboardData>(res);
}

export async function fetchFeatures(): Promise<{
  selected_count: number;
  raw_count: number;
  features: FeatureSchemaItem[];
}> {
  const res = await fetch(`${API_BASE}/api/features`);
  return parseJsonOrThrow(res);
}

export async function fetchSamples(): Promise<{
  count: number;
  samples: SampleFlow[];
}> {
  const res = await fetch(`${API_BASE}/api/samples`);
  return parseJsonOrThrow(res);
}

export async function fetchModelMetrics(): Promise<ModelMetricsResponse> {
  const res = await fetch(`${API_BASE}/api/model/metrics`);
  return parseJsonOrThrow<ModelMetricsResponse>(res);
}

export async function fetchModelComparison(): Promise<ModelComparisonResponse> {
  const res = await fetch(`${API_BASE}/api/model/comparison`);
  return parseJsonOrThrow<ModelComparisonResponse>(res);
}

export async function fetchOptimizationResults(): Promise<OptimizationResultsResponse> {
  const res = await fetch(`${API_BASE}/api/optimization/results`);
  return parseJsonOrThrow<OptimizationResultsResponse>(res);
}

export async function predictSingleFlow(
  features: Record<string, number>,
  modelType: 'optimized' | 'baseline' = 'optimized',
  fillMissingWithMedian = false
): Promise<SinglePredictionResult> {
  const res = await fetch(`${API_BASE}/api/predict`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      features,
      model_type: modelType,
      fill_missing_with_median: fillMissingWithMedian,
    }),
  });
  return parseJsonOrThrow<SinglePredictionResult>(res);
}

export async function predictBatchCsv(
  file: File,
  modelType: 'optimized' | 'baseline' = 'optimized'
): Promise<BatchPredictionResult> {
  const formData = new FormData();
  formData.append('file', file);
  const res = await fetch(
    `${API_BASE}/api/predict/batch?model_type=${encodeURIComponent(modelType)}`,
    {
      method: 'POST',
      body: formData,
    }
  );
  return parseJsonOrThrow<BatchPredictionResult>(res);
}

export function getSampleCsvDownloadUrl(): string {
  return `${API_BASE}/api/samples/csv`;
}
