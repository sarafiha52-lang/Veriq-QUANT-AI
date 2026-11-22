export interface MediaMetadata {
  filename: string;
  mime_type: string;
  file_size_bytes: number;
  media_type: "image" | "video";
  dimensions: [number, number];
  frame_count?: number;
  fps?: number | null;
  duration_seconds?: number | null;
}

export interface TensorStats {
  mean: number;
  std: number;
  min_val: number;
  max_val: number;
}

export interface ViTFeatureResponse {
  model: string;
  native_feature_dim: number;
  extracted_shape: number[];
  l2_norm: number;
  projection_applied: boolean;
  intermediate_dim: number | null;
  feature_summary: TensorStats;
}

export interface CompressionResponse {
  method: string;
  target_dim: number;
  compressed_shape: number[];
  latent_vector: number[];
  variance_explained_ratio?: number[];
  cumulative_variance?: number;
  reconstruction_error?: number;
}

export interface QuantumAnalyticsResponse {
  simulator_backend: string;
  qubit_count: number;
  ansatz: string;
  layers: number;
  measurement_observables: string[];
  expectation_values: number[];
  state_purity: number;
  execution_time_ms: number;
}

export interface ScientificEvaluation {
  classification_label: string;
  reference_distance_mahalanobis: number;
  anomaly_score_normalized: number;
  baseline_comparison: {
    classical_rbf_affinity: number;
    quantum_mean_polarization: number;
    methodology_delta: number;
  };
  disclaimer: string;
}

export interface AnalysisExecutionTimings {
  validation_ms: number;
  ingestion_ms: number;
  vit_extraction_ms: number;
  compression_ms: number;
  quantum_circuit_ms: number;
  total_ms: number;
}

export interface AnalysisResult {
  analysis_id: string;
  timestamp: string;
  media_metadata: MediaMetadata;
  classical_vision: ViTFeatureResponse;
  compression: CompressionResponse;
  quantum_analytics: QuantumAnalyticsResponse;
  scientific_evaluation: ScientificEvaluation;
  execution_timings: AnalysisExecutionTimings;
}
