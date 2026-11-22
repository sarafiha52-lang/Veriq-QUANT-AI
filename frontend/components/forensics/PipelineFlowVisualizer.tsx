"use client";

import React, { useState } from "react";
import {
  FileImage,
  Cpu,
  Layers,
  Atom,
  BarChart3,
  ArrowRight,
  Info,
  ChevronDown,
  ChevronUp,
  ShieldAlert,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";

interface PipelineStage {
  step: string;
  name: string;
  tagline: string;
  icon: React.ElementType;
  ioSummary: { in: string; out: string };
  technicalSpecs: {
    tensorIn: string;
    tensorOut: string;
    algorithm: string;
    calibration: string;
  };
  status: string;
}

const stages: PipelineStage[] = [
  {
    step: "01",
    name: "Media Input",
    tagline: "Content verification and uniform tensor preparation.",
    icon: FileImage,
    ioSummary: { in: "Raw Image / Video", out: "224×224 Tensor" },
    technicalSpecs: {
      tensorIn: "Raw bytes (≤ 20 MB ceiling)",
      tensorOut: "Normalized tensor [B, 3, 224, 224]",
      algorithm: "Bicubic bilinear interpolation with ImageNet normalization",
      calibration: "Strict magic-byte header validation (JPEG, PNG, WebP, MP4)",
    },
    status: "Active",
  },
  {
    step: "02",
    name: "Vision Transformer",
    tagline: "High-dimensional visual feature extraction.",
    icon: Cpu,
    ioSummary: { in: "224×224 Tensor", out: "768-d Vector" },
    technicalSpecs: {
      tensorIn: "Batch tensor [B, 3, 224, 224]",
      tensorOut: "CLS embedding [B, 768]",
      algorithm: "ViT-B/16 architecture (12 multi-head attention layers, 86M params)",
      calibration: "Pretrained ImageNet-1K weights evaluated in deterministic eval() mode",
    },
    status: "Operational",
  },
  {
    step: "03",
    name: "PCA Compression",
    tagline: "Orthogonal subspace manifold projection.",
    icon: Layers,
    ioSummary: { in: "768-d Vector", out: "d=4 or d=8 Latent" },
    technicalSpecs: {
      tensorIn: "Dense features [B, 768]",
      tensorOut: "Compressed coordinates [B, 4] or [B, 8]",
      algorithm: "Principal Component Analysis on calibrated reference corpus",
      calibration: "Captures 86.46% (d=4) and 92.10% (d=8) of total feature variance",
    },
    status: "Calibrated",
  },
  {
    step: "04",
    name: "Quantum VQC",
    tagline: "Parameterized Hilbert space circuit simulation.",
    icon: Atom,
    ioSummary: { in: "Latent Coordinates", out: "Quantum State |ψ⟩" },
    technicalSpecs: {
      tensorIn: "Bounded latent vector [B, d]",
      tensorOut: "Multi-qubit statevector in 2^d Hilbert space",
      algorithm: "PennyLane StronglyEntanglingLayers (2 variational layers)",
      calibration: "Calibrated arctan angle encoding: θ_i = 2 · arctan(z_i / σ_i)",
    },
    status: "Simulated",
  },
  {
    step: "05",
    name: "Forensic Output",
    tagline: "Expectation observables & anomaly distance.",
    icon: BarChart3,
    ioSummary: { in: "Statevector |ψ⟩", out: "Observables ⟨Zi⟩" },
    technicalSpecs: {
      tensorIn: "Quantum state |ψ⟩",
      tensorOut: "Pauli-Z expectations ⟨Z_0⟩...⟨Z_d-1⟩ ∈ [-1, +1]",
      algorithm: "Hermitian observable measurement + Mahalanobis reference scoring",
      calibration: "Baseline distance calibrated against empirical synthetic corpus",
    },
    status: "Verified",
  },
];

export const PipelineFlowVisualizer: React.FC = () => {
  const [showTechnicalSpecs, setShowTechnicalSpecs] = useState(false);

  return (
    <div className="w-full bg-surface border border-borderSubtle rounded-sm p-4 sm:p-5 space-y-4">
      {/* Visualizer Top Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-borderSubtle">
        <div>
          <div className="flex items-center gap-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-primaryText">
              Forensic Analysis Pipeline Flow
            </h3>
            <Badge variant="sage" className="text-[10px]">
              Deterministic
            </Badge>
          </div>
          <p className="text-xs text-secondaryText mt-0.5">
            Five-stage pipeline converting raw media pixels into quantum observable vectors.
          </p>
        </div>

        <button
          type="button"
          onClick={() => setShowTechnicalSpecs(!showTechnicalSpecs)}
          className="inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-mono rounded-sm border border-borderStrong bg-subtle text-primaryText hover:bg-surface transition-colors self-start sm:self-auto cursor-pointer"
          aria-expanded={showTechnicalSpecs}
        >
          <Info className="w-3.5 h-3.5 text-[#8fa28a]" />
          <span>{showTechnicalSpecs ? "Hide Technical Details" : "Inspect Technical Details"}</span>
          {showTechnicalSpecs ? (
            <ChevronUp className="w-3.5 h-3.5 ml-0.5 text-mutedText" />
          ) : (
            <ChevronDown className="w-3.5 h-3.5 ml-0.5 text-mutedText" />
          )}
        </button>
      </div>

      {/* Five-Stage Horizontal Flow with Responsive Wrapping */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
        {stages.map((stage, idx) => {
          const Icon = stage.icon;
          const isLast = idx === stages.length - 1;

          return (
            <div
              key={stage.step}
              className="flex flex-col justify-between p-3.5 rounded-sm border border-borderSubtle bg-subtle/50 hover:bg-subtle transition-colors space-y-3"
            >
              {/* Header: Stage Number & Icon */}
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="text-[11px] font-mono font-bold text-[#8fa28a]">
                    STAGE {stage.step}
                  </span>
                  <div className="w-6 h-6 rounded-sm bg-surface border border-borderStrong flex items-center justify-center text-secondaryText">
                    <Icon className="w-3.5 h-3.5" />
                  </div>
                </div>

                <div>
                  <h4 className="text-xs font-semibold text-primaryText">
                    {stage.name}
                  </h4>
                  <p className="text-[11px] text-secondaryText mt-0.5 leading-snug">
                    {stage.tagline}
                  </p>
                </div>
              </div>

              {/* Clean I/O Indicator */}
              <div className="text-[11px] font-mono bg-surface p-2 rounded-sm border border-borderSubtle space-y-1">
                <div className="flex items-center justify-between gap-1 text-mutedText">
                  <span>IN:</span>
                  <span className="text-secondaryText font-medium text-right">
                    {stage.ioSummary.in}
                  </span>
                </div>
                <div className="flex items-center justify-between gap-1 text-mutedText pt-1 border-t border-borderSubtle">
                  <span>OUT:</span>
                  <span className="text-primaryText font-bold text-right">
                    {stage.ioSummary.out}
                  </span>
                </div>
              </div>

              {/* Status Indicator */}
              <div className="flex items-center justify-between pt-1">
                <Badge variant={isLast ? "gold" : "sage"} className="text-[10px]">
                  {stage.status}
                </Badge>
                {!isLast && (
                  <span className="text-xs font-mono text-mutedText hidden lg:inline">
                    &rarr;
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Expandable Technical Deep-Dive Details */}
      {showTechnicalSpecs && (
        <div className="p-4 rounded-sm border border-borderStrong bg-surface space-y-3 animate-in fade-in duration-200">
          <div className="flex items-center justify-between border-b border-borderSubtle pb-2">
            <h4 className="text-xs font-semibold text-primaryText uppercase tracking-wider">
              Mathematical & System Specifications
            </h4>
            <span className="text-[11px] font-mono text-mutedText">
              Deterministic Runtime Baseline
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3">
            {stages.map((stage) => (
              <div key={stage.step} className="p-2.5 rounded-sm bg-subtle/60 border border-borderSubtle text-[11px] space-y-2">
                <p className="font-semibold text-xs text-primaryText">
                  {stage.step}. {stage.name}
                </p>
                <div>
                  <span className="font-mono text-[10px] text-mutedText uppercase block">Input Tensor:</span>
                  <span className="text-secondaryText font-mono">{stage.technicalSpecs.tensorIn}</span>
                </div>
                <div>
                  <span className="font-mono text-[10px] text-mutedText uppercase block">Output Tensor:</span>
                  <span className="text-primaryText font-mono font-medium">{stage.technicalSpecs.tensorOut}</span>
                </div>
                <div>
                  <span className="font-mono text-[10px] text-mutedText uppercase block">Algorithm:</span>
                  <span className="text-secondaryText">{stage.technicalSpecs.algorithm}</span>
                </div>
                <div>
                  <span className="font-mono text-[10px] text-mutedText uppercase block">Calibration:</span>
                  <span className="text-secondaryText">{stage.technicalSpecs.calibration}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Academic Disclaimer Notice */}
      <div className="p-3 rounded-sm bg-[#fdf8ee] dark:bg-[#c8a96b]/10 border border-[#c8a96b]/30 text-xs text-[#8c6721] dark:text-[#c8a96b] flex items-start gap-2.5 leading-relaxed">
        <ShieldAlert className="w-4 h-4 shrink-0 mt-0.5 text-[#c8a96b]" />
        <span>
          <strong>Academic Research Notice:</strong> Multi-qubit expectation values represent exploratory forensic observables calibrated against algorithmic benchmarks. Metrics must not be cited as definitive legal proof of deepfake manipulation or quantum computational advantage.
        </span>
      </div>
    </div>
  );
};
