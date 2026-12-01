import type {
  BatchPredictionResult,
  FeatureSchemaItem,
  ModelInfo,
  SampleFlow,
  SinglePredictionResult,
} from '../types/nids';

const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, '') || '';

async function parseJsonOrThrow<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let message = `Request failed with status ${res.status}`;
    try {
      const body = await res.json();
      if (body && typeof body.detail === 'string') {
        message = body.detail;
      }
    } catch {
      // Ignore JSON parse errors on error body
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

export async function fetchHealth(): Promise<{
  status: string;
  model_loaded: boolean;
  model_name: string;
  feature_count: number;
}> {
  const res = await fetch(`${API_BASE}/api/health`);
  return parseJsonOrThrow(res);
}

export async function fetchModelInfo(): Promise<ModelInfo> {
  const res = await fetch(`${API_BASE}/api/model-info`);
  return parseJsonOrThrow<ModelInfo>(res);
}

export async function fetchFeatureSchema(): Promise<{
  count: number;
  features: FeatureSchemaItem[];
}> {
  const res = await fetch(`${API_BASE}/api/features`);
  return parseJsonOrThrow(res);
}

export async function fetchSampleFlows(): Promise<{
  count: number;
  samples: SampleFlow[];
}> {
  const res = await fetch(`${API_BASE}/api/samples`);
  return parseJsonOrThrow(res);
}

export async function predictSingleFlow(
  features: Record<string, number>,
  fillMissingWithMedian = false
): Promise<SinglePredictionResult> {
  const res = await fetch(`${API_BASE}/api/predict`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      features,
      fill_missing_with_median: fillMissingWithMedian,
    }),
  });
  return parseJsonOrThrow<SinglePredictionResult>(res);
}

export async function predictBatchCsv(file: File): Promise<BatchPredictionResult> {
  const formData = new FormData();
  formData.append('file', file);

  const res = await fetch(`${API_BASE}/api/predict/batch`, {
    method: 'POST',
    body: formData,
  });
  return parseJsonOrThrow<BatchPredictionResult>(res);
}

export function getSampleCsvDownloadUrl(): string {
  return `${API_BASE}/api/samples/csv`;
}
