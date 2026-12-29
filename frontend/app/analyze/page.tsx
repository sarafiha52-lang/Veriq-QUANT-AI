"use client";

import React, { useState, useRef } from "react";
import Link from "next/link";
import {
  UploadCloud,
  FileImage,
  Video,
  Play,
  RotateCcw,
  CheckCircle2,
  AlertTriangle,
  Cpu,
  Atom,
  Download,
  Printer,
  Sparkles,
  Info,
  Clock,
} from "lucide-react";
import { AnalysisResult } from "@/types/analysis";
import { QuantumBarChart } from "@/components/visualizers/QuantumBarChart";
import { TensorTraceViewer } from "@/components/visualizers/TensorTraceViewer";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";
import { useHistory } from "@/context/HistoryContext";

export default function AnalyzePage() {
  const { addRecord } = useHistory();
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [targetDim, setTargetDim] = useState<4 | 8>(4);
  const [apply512, setApply512] = useState<boolean>(false);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const handleFileChange = (selectedFile: File) => {
    setError(null);
    setResult(null);

    // Validate size (20 MB ceiling)
    if (selectedFile.size > 20 * 1024 * 1024) {
      setError("Payload size exceeds maximum threshold of 20 MB.");
      return;
    }

    setFile(selectedFile);
    if (selectedFile.type.startsWith("image/")) {
      const url = URL.createObjectURL(selectedFile);
      setPreviewUrl(url);
    } else {
      setPreviewUrl(null);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileChange(e.dataTransfer.files[0]);
    }
  };

  const handleReset = () => {
    setFile(null);
    setPreviewUrl(null);
    setResult(null);
    setError(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const handleDownloadJSON = () => {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `qveritas-analysis-${result.analysis_id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("target_dimension", targetDim.toString());
      formData.append("apply_512_projection", apply512.toString());

      // Submit through server-side proxy route (/api/analyze)
      // The browser never touches, carries, or exposes privileged backend API secrets
      const res = await fetch("/api/analyze", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        let errMsg = errData.detail || errData.message || `Server responded with HTTP ${res.status}`;
        if (res.status === 401) {
          errMsg = "Authentication Required: Valid backend API credentials required on server proxy.";
        } else if (res.status === 429) {
          errMsg = "Rate Limit Exceeded: Client request rate limit reached. Please wait before retrying.";
        } else if (res.status === 503) {
          errMsg = "Server At Capacity: Maximum concurrent analyses in progress. Please retry in a few moments.";
        } else if (res.status === 504) {
          errMsg = "Processing Timeout: Analysis exceeded the maximum permitted execution time.";
        }
        throw new Error(errMsg);
      }

      const queued = await res.json();
      if (res.status !== 202 || !queued.job_id) {
        throw new Error(queued.detail || "Backend did not return a valid analysis job.");
      }

      // Poll short serverless requests while Railway performs CPU-bound ViT/VQC inference.
      let completedResult: AnalysisResult | null = null;
      for (let attempt = 0; attempt < 120; attempt += 1) {
        await new Promise((resolve) => setTimeout(resolve, 1500));
        const statusRes = await fetch(
          `/api/analyze/status?job_id=${encodeURIComponent(queued.job_id)}`,
          { method: "GET", cache: "no-store" }
        );
        if (!statusRes.ok) {
          const statusError = await statusRes.json().catch(() => ({}));
          if (statusRes.status === 502 || statusRes.status === 504) continue;
          throw new Error(statusError.detail || `Analysis status check failed (HTTP ${statusRes.status}).`);
        }

        const job = await statusRes.json();
        if (job.status === "completed" && job.result) {
          completedResult = job.result as AnalysisResult;
          break;
        }
        if (job.status === "failed") {
          throw new Error(job.detail || "The analysis worker could not process this image.");
        }
      }

      if (!completedResult) {
        throw new Error("Analysis is taking longer than expected. Please retry; the server may still be processing the job.");
      }
      setResult(completedResult);
      addRecord(completedResult);
    } catch (err: any) {
      setError(err.message || "Failed to execute media analysis pipeline.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-5">
      {/* 1. Liquid Translucent Workstation Header */}
      <PageHeader
        title="Image Forensics Workstation"
        subtitle="Ingest target asset • Extract native 768-dim ViT-B/16 features • PCA compress • Simulate PennyLane VQC observables"
        breadcrumbs={[{ label: "Overview", href: "/" }, { label: "Image Forensics" }]}
        badges={
          <Badge variant="sage" className="text-[10px] font-mono">
            VIT-B/16 • PENNYLANE VQC
          </Badge>
        }
        actions={
          <>
            {file && (
              <Button variant="outline" size="sm" onClick={handleReset}>
                <RotateCcw className="w-3.5 h-3.5 mr-1" />
                Reset Asset
              </Button>
            )}
            <Link href="/history">
              <Button variant="secondary" size="sm" className="flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5" />
                <span>Audit Ledger</span>
              </Button>
            </Link>
          </>
        }
      />

      {/* 2. Main Two-Column Analysis Workstation Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Left Column: Media Ingestion & Circuit Configuration (5 cols) */}
        <div className="lg:col-span-5 space-y-4">
          <Card>
            <CardHeader className="py-3 px-4">
              <CardTitle className="text-xs">Asset Ingestion & Circuit Setup</CardTitle>
              <CardDescription className="text-[11px]">
                Hardware targets and dimensional constraints
              </CardDescription>
            </CardHeader>
            <CardContent className="p-4 pt-2 space-y-4">
              {/* Drag & Drop Zone */}
              <div
                onDragOver={(e) => e.preventDefault()}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className="border border-dashed border-borderStrong hover:border-[#8fa28a] rounded-sm p-5 text-center cursor-pointer transition-colors bg-subtle/40"
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".png,.jpg,.jpeg,.mp4"
                  className="hidden"
                  onChange={(e) => e.target.files?.[0] && handleFileChange(e.target.files[0])}
                />
                <UploadCloud className="w-7 h-7 text-mutedText mx-auto mb-1.5" />
                <p className="text-xs font-semibold text-primaryText">
                  Drop image or video to authenticate
                </p>
                <p className="text-[10px] text-mutedText font-mono mt-0.5">
                  PNG &bull; JPG &bull; MP4 &bull; Max 20 MB
                </p>
              </div>

              {/* Selected File Details */}
              {file && (
                <div className="space-y-2">
                  <div className="flex items-center justify-between p-2 rounded-sm bg-subtle border border-borderSubtle text-xs font-mono">
                    <div className="flex items-center gap-2 truncate">
                      {file.type.startsWith("video") ? (
                        <Video className="w-4 h-4 text-[#c8a96b] shrink-0" />
                      ) : (
                        <FileImage className="w-4 h-4 text-[#8fa28a] shrink-0" />
                      )}
                      <span className="truncate text-primaryText font-medium">{file.name}</span>
                    </div>
                    <span className="text-mutedText text-[11px] shrink-0 ml-2">
                      {(file.size / (1024 * 1024)).toFixed(2)} MB
                    </span>
                  </div>

                  {file.type.startsWith("video") && (
                    <div className="p-2.5 rounded-sm bg-[#fdf8ee] dark:bg-[#c8a96b]/15 border border-[#c8a96b]/40 text-[10px] text-[#8c6721] dark:text-[#c8a96b] font-mono flex items-start gap-2 leading-relaxed">
                      <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                      <span>
                        <strong>Frame Aggregation Mode:</strong> Extracts 16 uniformly spaced frames and computes mean ViT feature pooling. Evaluates static manifold alignment.
                      </span>
                    </div>
                  )}
                </div>
              )}

              {/* Image Preview Viewport */}
              {previewUrl && (
                <div className="relative rounded-sm overflow-hidden border border-borderSubtle max-h-52 bg-subtle/50 flex items-center justify-center p-1">
                  <img
                    src={previewUrl}
                    alt="Ingested Target Preview"
                    className="max-h-48 object-contain rounded-sm"
                  />
                </div>
              )}

              {/* Quantum Register Dimension Toggle */}
              <div className="space-y-1.5 pt-2 border-t border-borderSubtle">
                <label className="text-[11px] font-mono uppercase tracking-wider text-mutedText block">
                  Quantum Register Dimension:
                </label>
                <div className="grid grid-cols-2 gap-2">
                  <button
                    type="button"
                    onClick={() => setTargetDim(4)}
                    className={`py-1.5 px-3 rounded-sm text-xs font-mono border transition-all cursor-pointer ${
                      targetDim === 4
                        ? "bg-[#edf3eb] dark:bg-[#8fa28a]/20 border-[#8fa28a] text-[#2c4a27] dark:text-[#c7d3c0] font-bold shadow-xs"
                        : "bg-subtle border-borderSubtle text-mutedText hover:text-primaryText"
                    }`}
                  >
                    d = 4 Qubits (4 Wires)
                  </button>
                  <button
                    type="button"
                    onClick={() => setTargetDim(8)}
                    className={`py-1.5 px-3 rounded-sm text-xs font-mono border transition-all cursor-pointer ${
                      targetDim === 8
                        ? "bg-[#edf3eb] dark:bg-[#8fa28a]/20 border-[#8fa28a] text-[#2c4a27] dark:text-[#c7d3c0] font-bold shadow-xs"
                        : "bg-subtle border-borderSubtle text-mutedText hover:text-primaryText"
                    }`}
                  >
                    d = 8 Qubits (8 Wires)
                  </button>
                </div>
              </div>

              {/* Intermediate Projection Toggle */}
              <div className="flex items-center justify-between text-xs font-mono pt-1">
                <span className="text-secondaryText text-[11px]">768→512 Projection:</span>
                <button
                  type="button"
                  onClick={() => setApply512(!apply512)}
                  className={`px-2.5 py-1 rounded-sm border text-[10px] cursor-pointer transition-colors ${
                    apply512
                      ? "bg-[#fdf8ee] dark:bg-[#c8a96b]/20 border-[#c8a96b] text-[#8c6721] dark:text-[#c8a96b] font-semibold"
                      : "bg-subtle border-borderSubtle text-mutedText"
                  }`}
                >
                  {apply512 ? "ACTIVE (PROJECTED)" : "BYPASS (DIRECT 768)"}
                </button>
              </div>

              {/* Pipeline Trigger Button */}
              <Button
                variant="default"
                size="lg"
                onClick={handleAnalyze}
                disabled={!file || loading}
                loading={loading}
                className="w-full text-xs font-semibold py-2.5"
              >
                <Play className="w-3.5 h-3.5 mr-1" />
                <span>{loading ? "Analyzing Media..." : "Execute Quantum Forensic Pipeline"}</span>
              </Button>

              {/* Error Alert Banner */}
              {error && (
                <div className="p-3 rounded-sm bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-800/40 text-xs text-red-700 dark:text-red-300 font-mono flex items-start gap-2">
                  <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                  <span>{error}</span>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right Column: Forensic Results, Expectation Spectrum & Waterfall (7 cols) */}
        <div className="lg:col-span-7 space-y-4">
          {result ? (
            <div className="space-y-4">
              {/* Executive Evaluation Dossier Card */}
              <div className="border border-borderSubtle bg-surface rounded-md p-4 sm:p-5 space-y-3.5 shadow-sm">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-borderSubtle pb-2.5">
                  <div>
                    <span className="text-[10px] font-mono uppercase tracking-wider text-mutedText">
                      FORENSIC EVALUATION DOSSIER
                    </span>
                    <h3 className="text-xs font-bold text-primaryText font-mono">
                      ID: {result.analysis_id}
                    </h3>
                  </div>

                  <div className="flex items-center gap-2">
                    <Badge variant="sage" className="font-mono text-[10px]">
                      {result.scientific_evaluation.classification_label}
                    </Badge>
                    <Button variant="outline" size="sm" onClick={handleDownloadJSON} title="Download Raw Analysis JSON">
                      <Download className="w-3.5 h-3.5 mr-1" />
                      JSON
                    </Button>
                  </div>
                </div>

                {/* 3 Quantitative Metric Boxes */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 font-mono text-xs">
                  <div className="bg-subtle/50 p-2.5 rounded-sm border border-borderSubtle">
                    <span className="text-mutedText text-[10px]">Mahalanobis Distance:</span>
                    <p className="text-base font-bold text-primaryText mt-0.5">
                      {result.scientific_evaluation.reference_distance_mahalanobis?.toFixed(4) || "N/A"}
                    </p>
                  </div>
                  <div className="bg-subtle/50 p-2.5 rounded-sm border border-borderSubtle">
                    <span className="text-mutedText text-[10px]">Normalized Anomaly:</span>
                    <p className="text-base font-bold text-[#c8a96b] mt-0.5">
                      {result.scientific_evaluation.anomaly_score_normalized?.toFixed(2) || "N/A"}
                    </p>
                  </div>
                  <div className="bg-subtle/50 p-2.5 rounded-sm border border-borderSubtle">
                    <span className="text-mutedText text-[10px]">Classical RBF Affinity:</span>
                    <p className="text-base font-bold text-secondaryText mt-0.5">
                      {result.scientific_evaluation.baseline_comparison?.classical_rbf_affinity || 0}
                    </p>
                  </div>
                </div>

                {/* Compressed Latent Vector Array */}
                <div className="p-2.5 rounded-sm bg-subtle border border-borderSubtle font-mono text-[11px] space-y-1">
                  <div className="flex items-center justify-between text-mutedText text-[10px]">
                    <span>Latent Manifold Coordinates (z0 ... z{result.compression.target_dim - 1}):</span>
                    <span>Cumulative Var: {((result.compression.cumulative_variance || 0) * 100).toFixed(1)}%</span>
                  </div>
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {result.compression.latent_vector.map((val, idx) => (
                      <span key={idx} className="bg-surface border border-borderStrong px-1.5 py-0.5 rounded-sm text-primaryText text-[11px]">
                        z{idx}: <strong className="text-[#8fa28a]">{val.toFixed(3)}</strong>
                      </span>
                    ))}
                  </div>
                </div>

                {/* Academic Disclaimer Notice */}
                <p className="text-[10px] text-mutedText font-mono italic pt-1 border-t border-borderSubtle leading-relaxed">
                  {result.scientific_evaluation.disclaimer}
                </p>
              </div>

              {/* Quantum Pauli-Z Expectation Spectrum */}
              <QuantumBarChart
                observables={result.quantum_analytics.measurement_observables}
                expectationValues={result.quantum_analytics.expectation_values}
                executionTimeMs={result.quantum_analytics.execution_time_ms}
              />

              {/* Hardware Execution Trace Waterfall */}
              <TensorTraceViewer result={result} />
            </div>
          ) : (
            <div className="border border-borderSubtle bg-surface rounded-md p-10 text-center text-mutedText font-mono text-xs space-y-3 shadow-sm">
              <Cpu className="w-9 h-9 mx-auto text-[#8fa28a] animate-pulse" />
              <p className="text-primaryText font-semibold text-xs">Awaiting Media Execution</p>
              <p className="max-w-md mx-auto text-mutedText text-[11px] leading-relaxed">
                Ingest an asset on the left panel to execute the deterministic ViT-B/16 classical extractor,
                PCA manifold compression, and PennyLane VQC expectation simulation.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
