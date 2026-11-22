"use client";

import React from "react";
import { Cpu, Atom, Layers, Video, AlertTriangle } from "lucide-react";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";

export default function ModelsPage() {
  return (
    <div className="space-y-5">
      <PageHeader
        title="Model Registry & Architecture Specifications"
        subtitle="Verified on-disk artifacts: ViT-B/16, PCA d=4/d=8, Supervised Head v1.0.0, PennyLane VQC, and BiGRU Temporal Sequence v1"
        breadcrumbs={[{ label: "Overview", href: "/" }, { label: "Model Registry" }]}
        badges={<Badge variant="sage" dot dotColor="sage">4 ON-DISK ARTIFACT FAMILIES</Badge>}
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card variant="default">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Cpu className="w-4 h-4 text-[#526a4e] dark:text-[#8fa28a]" />
                1. Vision Transformer (ViT-B/16)
              </span>
              <Badge variant="sage">ACTIVE</Badge>
            </CardTitle>
            <CardDescription>Frozen classical representation backbone (`vit_extractor.py`)</CardDescription>
          </CardHeader>
          <CardContent className="grid grid-cols-2 gap-2.5 font-mono text-[11px]">
            <div className="p-2.5 rounded-sm surface-inset">
              <span className="text-mutedText text-[10px]">Weights:</span>
              <p className="font-semibold text-primaryText mt-0.5">IMAGENET1K_V1</p>
            </div>
            <div className="p-2.5 rounded-sm surface-inset">
              <span className="text-mutedText text-[10px]">Feature Dim:</span>
              <p className="font-semibold text-primaryText mt-0.5">768 [CLS]</p>
            </div>
            <div className="p-2.5 rounded-sm surface-inset">
              <span className="text-mutedText text-[10px]">Patch Size:</span>
              <p className="font-semibold text-primaryText mt-0.5">16 × 16 px</p>
            </div>
            <div className="p-2.5 rounded-sm surface-inset">
              <span className="text-mutedText text-[10px]">Mode:</span>
              <p className="font-semibold text-[#2c4a27] dark:text-[#c7d3c0] mt-0.5">eval() Frozen</p>
            </div>
          </CardContent>
        </Card>

        <Card variant="default">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Layers className="w-4 h-4 text-[#526a4e] dark:text-[#8fa28a]" />
                2. PCA Compression & Supervised Head
              </span>
              <Badge variant="sage">CALIBRATION ONLY</Badge>
            </CardTitle>
            <CardDescription>`artifacts/pca/pca_vit_d4.joblib`, `d8.joblib`, `vit_b16_supervised_head_1.0.0.joblib`</CardDescription>
          </CardHeader>
          <CardContent className="grid grid-cols-2 gap-2.5 font-mono text-[11px]">
            <div className="p-2.5 rounded-sm surface-inset">
              <span className="text-mutedText text-[10px]">PCA Targets:</span>
              <p className="font-semibold text-primaryText mt-0.5">d = 4 / d = 8</p>
            </div>
            <div className="p-2.5 rounded-sm surface-inset">
              <span className="text-mutedText text-[10px]">Head Type:</span>
              <p className="font-semibold text-primaryText mt-0.5">LogisticRegression</p>
            </div>
            <div className="p-2.5 rounded-sm surface-inset">
              <span className="text-mutedText text-[10px]">Eval Corpus:</span>
              <p className="font-semibold text-primaryText mt-0.5">Synthetic (N_test=6)</p>
            </div>
            <div className="p-2.5 rounded-sm surface-inset">
              <span className="text-mutedText text-[10px]">Real-Data Status:</span>
              <p className="font-semibold text-[#8c6721] dark:text-[#c8a96b] mt-0.5">Awaiting Corpus</p>
            </div>
          </CardContent>
        </Card>

        <Card variant="liquid">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Atom className="w-4 h-4 text-[#526a4e] dark:text-[#8fa28a]" />
                3. PennyLane Variational Circuit (VQC)
              </span>
              <Badge variant="sage">SIMULATOR</Badge>
            </CardTitle>
            <CardDescription>`quantum/circuits/vqc.py` • `default.qubit` CPU statevector</CardDescription>
          </CardHeader>
          <CardContent className="grid grid-cols-2 gap-2.5 font-mono text-[11px]">
            <div className="p-2.5 rounded-sm surface-solid">
              <span className="text-mutedText text-[10px]">Ansatz:</span>
              <p className="font-semibold text-primaryText mt-0.5">StronglyEntanglingLayers</p>
            </div>
            <div className="p-2.5 rounded-sm surface-solid">
              <span className="text-mutedText text-[10px]">Encoding:</span>
              <p className="font-semibold text-primaryText mt-0.5">Calibrated arctan RY</p>
            </div>
            <div className="p-2.5 rounded-sm surface-solid">
              <span className="text-mutedText text-[10px]">Inference Weights:</span>
              <p className="font-semibold text-primaryText mt-0.5">Fixed Reservoir (seed=42)</p>
            </div>
            <div className="p-2.5 rounded-sm surface-solid">
              <span className="text-mutedText text-[10px]">Observable:</span>
              <p className="font-semibold text-primaryText mt-0.5">Pauli-Z ⟨Zᵢ⟩</p>
            </div>
          </CardContent>
        </Card>

        <Card variant="warning">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Video className="w-4 h-4" />
                4. BiGRU Temporal Sequence Model v1
              </span>
              <Badge variant="warning">UNTRAINED WEIGHTS</Badge>
            </CardTitle>
            <CardDescription>`artifacts/classifiers/bigru_temporal_sequence_v1.pt`</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-[11px]">
            <div className="flex items-start gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>
                2-layer Bidirectional GRU with attention pooling and variable-length masking is architecturally verified, but its checkpoint is initialized without training on real video deepfake corpora.
              </span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
