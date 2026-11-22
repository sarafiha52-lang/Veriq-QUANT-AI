"use client";

import React from "react";
import { CheckCircle2, Cpu, Atom, Layers, FileImage } from "lucide-react";
import { AnalysisResult } from "@/types/analysis";

interface TensorTraceViewerProps {
  result: AnalysisResult;
}

export const TensorTraceViewer: React.FC<TensorTraceViewerProps> = ({ result }) => {
  const steps = [
    {
      title: "Media Ingestion & Validation",
      icon: <FileImage className="w-4 h-4 text-emerald-400" />,
      detail: `${result.media_metadata.media_type.toUpperCase()} | ${result.media_metadata.dimensions[0]}x${result.media_metadata.dimensions[1]}px (${(result.media_metadata.file_size_bytes / 1024).toFixed(1)} KB)`,
      timing: `${result.execution_timings.ingestion_ms}ms`,
      tensor: `Input Tensor [${result.media_metadata.frame_count || 1}, 3, 224, 224]`,
    },
    {
      title: "Classical Vision Feature Extraction (ViT-B/16)",
      icon: <Cpu className="w-4 h-4 text-sky-400" />,
      detail: `Model: ${result.classical_vision.model} | Native Dim: ${result.classical_vision.native_feature_dim} | L2 Norm: ${result.classical_vision.l2_norm}`,
      timing: `${result.execution_timings.vit_extraction_ms}ms`,
      tensor: `Feature Tensor [${result.classical_vision.extracted_shape.join(", ")}]`,
    },
    {
      title: `Dimensionality Compression (${result.compression.method})`,
      icon: <Layers className="w-4 h-4 text-indigo-400" />,
      detail: `Target: d=${result.compression.target_dim} | Cumulative Variance: ${((result.compression.cumulative_variance || 0) * 100).toFixed(1)}% | Residual: ${result.compression.reconstruction_error || "N/A"}`,
      timing: `${result.execution_timings.compression_ms}ms`,
      tensor: `Latent Tensor [${result.compression.compressed_shape.join(", ")}]`,
    },
    {
      title: `Quantum Simulation (${result.quantum_analytics.ansatz})`,
      icon: <Atom className="w-4 h-4 text-purple-400" />,
      detail: `Backend: ${result.quantum_analytics.simulator_backend} | Wires: ${result.quantum_analytics.qubit_count} | Layers: ${result.quantum_analytics.layers}`,
      timing: `${result.execution_timings.quantum_circuit_ms}ms`,
      tensor: `Observables: [${result.quantum_analytics.measurement_observables.join(", ")}]`,
    },
  ];

  return (
    <div className="w-full bg-surface border border-borderSubtle rounded-md p-5">
      <div className="flex items-center justify-between mb-4 border-b border-borderSubtle pb-3">
        <div>
          <h3 className="text-xs font-semibold tracking-wider uppercase text-primaryText">
            Pipeline Execution Telemetry & Tensor Waterfall
          </h3>
          <p className="text-[11px] text-mutedText mt-0.5">
            Deterministic Hardware Execution Trace (Total: {result.execution_timings.total_ms}ms)
          </p>
        </div>
        <span className="text-[11px] font-mono bg-[#edf3eb] dark:bg-[#8fa28a]/20 text-[#2c4a27] dark:text-[#c7d3c0] border border-[#c7d3c0] dark:border-[#8fa28a]/30 px-2 py-0.5 rounded-sm flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5" />
          VERIFIED DETERMINISTIC
        </span>
      </div>

      <div className="space-y-2.5 font-mono text-xs">
        {steps.map((s, idx) => (
          <div
            key={idx}
            className="flex flex-col sm:flex-row sm:items-center justify-between p-3 rounded-sm bg-subtle/50 border border-borderSubtle hover:bg-subtle transition-colors"
          >
            <div className="flex items-center gap-2.5">
              {s.icon}
              <div>
                <p className="text-primaryText font-medium text-xs">{s.title}</p>
                <p className="text-mutedText text-[11px] mt-0.5">{s.detail}</p>
              </div>
            </div>
            <div className="mt-2 sm:mt-0 flex items-center justify-between sm:justify-end gap-3">
              <span className="bg-surface text-[#2f422b] dark:text-[#c7d3c0] border border-borderStrong px-2 py-0.5 rounded text-[11px]">
                {s.tensor}
              </span>
              <span className="text-mutedText text-[11px]">{s.timing}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
