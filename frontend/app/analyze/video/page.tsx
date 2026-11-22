"use client";

import React, { useState, useRef } from "react";
import Link from "next/link";
import {
  Video,
  UploadCloud,
  Play,
  RotateCcw,
  AlertTriangle,
  CheckCircle2,
  Clock,
  Layers,
  Download,
  Info,
  Activity,
  Sliders,
  ChevronRight,
} from "lucide-react";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";

interface FrameResult {
  frame_index: number;
  timestamp_seconds: number;
  predicted_class: string;
  confidence: number;
  probabilities: Record<string, number>;
  temporal_divergence: number;
  is_anomaly: boolean;
}

interface SegmentAnomaly {
  segment_id: string;
  start_seconds: number;
  end_seconds: number;
  start_frame: number;
  end_frame: number;
  duration_seconds: number;
  mean_confidence: number;
  peak_temporal_divergence: number;
  anomaly_type: string;
  description: string;
}

interface LearnedSequencePrediction {
  model_name: string;
  architecture: string;
  predicted_class: string;
  confidence: number;
  probabilities: Record<string, number>;
  attention_weights: number[];
  temporal_anomaly_detected: boolean;
  inference_time_ms: number;
}

interface VideoAnalysisResult {
  analysis_id: string;
  video_filename: string;
  duration_seconds: number;
  fps: number;
  total_frames_in_video: number;
  sampled_frames_count: number;
  sampling_stride: number;
  video_level_prediction: string;
  video_level_confidence: number;
  video_level_probabilities: Record<string, number>;
  is_inconclusive: boolean;
  temporal_model_name: string;
  mean_temporal_divergence: number;
  max_temporal_divergence: number;
  temporal_inconsistency_index: number;
  learned_temporal_prediction?: LearnedSequencePrediction | null;
  frame_timeline: FrameResult[];
  detected_anomalous_segments: SegmentAnomaly[];
  execution_time_ms: number;
  disclaimer: string;
}

export default function VideoForensicsStudioPage() {
  const [file, setFile] = useState<File | null>(null);
  const [videoPreviewUrl, setVideoPreviewUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<VideoAnalysisResult | null>(null);
  const [selectedFrame, setSelectedFrame] = useState<FrameResult | null>(null);

  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const handleFileChange = (selectedFile: File) => {
    setError(null);
    setResult(null);
    setSelectedFrame(null);

    if (selectedFile.size > 50 * 1024 * 1024) {
      setError("Payload size exceeds maximum allowed video threshold of 50 MB.");
      return;
    }

    setFile(selectedFile);
    const url = URL.createObjectURL(selectedFile);
    setVideoPreviewUrl(url);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileChange(e.dataTransfer.files[0]);
    }
  };

  const handleReset = () => {
    setFile(null);
    setVideoPreviewUrl(null);
    setResult(null);
    setError(null);
    setSelectedFrame(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  const handleAnalyze = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await fetch("/api/analyze/video", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Video analysis failed with status ${res.status}`);
      }

      const data: VideoAnalysisResult = await res.json();
      setResult(data);
      if (data.frame_timeline && data.frame_timeline.length > 0) {
        setSelectedFrame(data.frame_timeline[0]);
      }
    } catch (err: any) {
      setError(err?.message || "Failed to complete temporal video forensics analysis.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadJSON = () => {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `qveritas-video-forensics-${result.analysis_id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-5">
      <PageHeader
        title="Temporal Video Forensics Studio"
        subtitle="Inter-frame manifold drift • BiGRU temporal attention sequence architecture • Splice anomaly localization"
        breadcrumbs={[{ label: "Overview", href: "/" }, { label: "Video Forensics" }]}
        badges={<Badge variant="mono">BiGRU + Cosine Drift</Badge>}
        actions={
          <Link href="/analyze">
            <Button variant="outline" size="sm">
              Image Forensics
            </Button>
          </Link>
        }
      />

      {/* Upload and Control Card */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 space-y-4">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-sm font-semibold">Video Specimen Ingestion</CardTitle>
              <CardDescription className="text-xs">
                Upload target .mp4 sequence (max 50 MB, up to 16 sampled keyframes)
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div
                onDragOver={(e) => e.preventDefault()}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className={`border-2 border-dashed rounded-lg p-5 text-center cursor-pointer transition-colors ${
                  file
                    ? "border-accent bg-accent/5"
                    : "border-borderSubtle hover:border-accent/40 bg-surface"
                }`}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="video/mp4"
                  className="hidden"
                  onChange={(e) => e.target.files?.[0] && handleFileChange(e.target.files[0])}
                />
                <UploadCloud className="w-8 h-8 mx-auto mb-2 text-mutedText" />
                <p className="text-xs font-medium text-primaryText">
                  {file ? file.name : "Click to select or drag video binary here"}
                </p>
                <p className="text-[11px] text-mutedText mt-1">
                  {file
                    ? `${(file.size / (1024 * 1024)).toFixed(2)} MB &bull; Container: MP4 (H.264 / AVC)`
                    : "Accepted format: .mp4 video container"}
                </p>
              </div>

              {videoPreviewUrl && (
                <div className="rounded-md overflow-hidden border border-borderSubtle bg-black">
                  <video
                    src={videoPreviewUrl}
                    controls
                    className="w-full max-h-48 object-contain mx-auto"
                  />
                </div>
              )}

              {error && (
                <div className="p-3 rounded-md bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-start gap-2">
                  <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0" />
                  <span>{error}</span>
                </div>
              )}

              <div className="flex items-center gap-2 pt-1">
                <Button
                  onClick={handleAnalyze}
                  disabled={!file || loading}
                  className="w-full flex items-center justify-center gap-2"
                >
                  <Play className="w-3.5 h-3.5" />
                  {loading ? "Processing Sequence..." : "Run Temporal Forensics"}
                </Button>
                {file && (
                  <Button variant="outline" size="sm" onClick={handleReset} disabled={loading}>
                    <RotateCcw className="w-3.5 h-3.5" />
                  </Button>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Workflow Architecture Card */}
          <Card variant="subtle">
            <CardHeader className="pb-2">
              <CardTitle className="text-xs font-semibold text-secondaryText uppercase tracking-wider">
                Forensics Multi-Stage Pipeline
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-[11px] text-mutedText font-mono">
              <div className="flex items-center justify-between">
                <span>1. Uniform Temporal Stride</span>
                <span className="text-primaryText">K=16 Frames</span>
              </div>
              <div className="flex items-center justify-between">
                <span>2. Vision Transformer</span>
                <span className="text-primaryText">ViT-B/16 (768-D)</span>
              </div>
              <div className="flex items-center justify-between">
                <span>3. Sequence Dynamics</span>
                <span className="text-primaryText">1 - cos(f_t, f_t-1)</span>
              </div>
              <div className="flex items-center justify-between">
                <span>4. Deep Sequence Head</span>
                <span className="text-primaryText">BiGRU + Attention</span>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Results Studio Area */}
        <div className="lg:col-span-7 space-y-4">
          {!result && !loading && (
            <div className="h-full min-h-[320px] rounded-lg border border-dashed border-borderSubtle bg-surface/50 flex flex-col items-center justify-center p-8 text-center">
              <Video className="w-10 h-10 text-mutedText/40 mb-3" />
              <h3 className="text-sm font-semibold text-secondaryText">Awaiting Video Analysis Execution</h3>
              <p className="text-xs text-mutedText max-w-sm mt-1">
                Select an MP4 video specimen to extract keyframe visual features, evaluate inter-frame manifold drift, and localize temporal splices.
              </p>
            </div>
          )}

          {loading && (
            <div className="h-full min-h-[320px] rounded-lg border border-borderSubtle bg-surface flex flex-col items-center justify-center p-8 text-center space-y-3">
              <div className="w-8 h-8 rounded-full border-2 border-accent border-t-transparent animate-spin" />
              <p className="text-xs font-medium text-primaryText">Executing Uniform Keyframe Decoding & BiGRU Inference</p>
              <p className="text-[11px] text-mutedText font-mono">ViT-B/16 Feature Extraction &bull; Cosine Drift &bull; Attention Pooling</p>
            </div>
          )}

          {result && (
            <div className="space-y-4">
              {/* Verdict Summary Card */}
              <Card>
                <CardHeader className="pb-3 border-b border-borderSubtle">
                  <div className="flex items-center justify-between">
                    <div>
                      <CardTitle className="text-base font-bold text-primaryText flex items-center gap-2">
                        {result.video_level_prediction === "authentic" ? (
                          <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                        ) : result.video_level_prediction === "inconclusive" ? (
                          <AlertTriangle className="w-5 h-5 text-amber-400" />
                        ) : (
                          <AlertTriangle className="w-5 h-5 text-rose-400" />
                        )}
                        Video Verdict: {result.video_level_prediction.toUpperCase()}
                      </CardTitle>
                      <CardDescription className="text-xs mt-0.5">
                        Analysis ID: <span className="font-mono text-primaryText">{result.analysis_id}</span> &bull; {result.duration_seconds}s ({result.total_frames_in_video} frames @ {result.fps} fps)
                      </CardDescription>
                    </div>
                    <div className="text-right">
                      <div className="text-lg font-bold font-mono text-primaryText">
                        {(result.video_level_confidence * 100).toFixed(1)}%
                      </div>
                      <div className="text-[10px] text-mutedText uppercase tracking-wider">Confidence</div>
                    </div>
                  </div>
                </CardHeader>
                <CardContent className="pt-4 space-y-4">
                  {/* Probability distribution */}
                  <div className="space-y-1.5">
                    <div className="flex justify-between text-xs text-secondaryText">
                      <span>Probability Spectrum:</span>
                      <span className="font-mono text-[11px]">
                        Auth: {(result.video_level_probabilities.authentic * 100).toFixed(1)}% &bull; Manip: {(result.video_level_probabilities.manipulated * 100).toFixed(1)}% &bull; AI: {((result.video_level_probabilities.ai_generated || 0) * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="h-2 rounded-full bg-subtle overflow-hidden flex">
                      <div
                        style={{ width: `${result.video_level_probabilities.authentic * 100}%` }}
                        className="bg-emerald-500 h-full transition-all"
                        title="Authentic"
                      />
                      <div
                        style={{ width: `${result.video_level_probabilities.manipulated * 100}%` }}
                        className="bg-rose-500 h-full transition-all"
                        title="Manipulated"
                      />
                      <div
                        style={{ width: `${(result.video_level_probabilities.ai_generated || 0) * 100}%` }}
                        className="bg-purple-500 h-full transition-all"
                        title="AI Generated"
                      />
                    </div>
                  </div>

                  {/* Core Metrics Grid */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-1 font-mono text-xs">
                    <div className="p-2 rounded bg-subtle border border-borderSubtle">
                      <div className="text-[10px] text-mutedText uppercase">Sampled Frames</div>
                      <div className="font-bold text-primaryText mt-0.5">{result.sampled_frames_count}</div>
                    </div>
                    <div className="p-2 rounded bg-subtle border border-borderSubtle">
                      <div className="text-[10px] text-mutedText uppercase">Mean Divergence</div>
                      <div className="font-bold text-primaryText mt-0.5">{result.mean_temporal_divergence.toFixed(4)}</div>
                    </div>
                    <div className="p-2 rounded bg-subtle border border-borderSubtle">
                      <div className="text-[10px] text-mutedText uppercase">Peak Divergence</div>
                      <div className="font-bold text-primaryText mt-0.5">{result.max_temporal_divergence.toFixed(4)}</div>
                    </div>
                    <div className="p-2 rounded bg-subtle border border-borderSubtle">
                      <div className="text-[10px] text-mutedText uppercase">Execution Time</div>
                      <div className="font-bold text-primaryText mt-0.5">{result.execution_time_ms.toFixed(0)} ms</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Deep Learned Sequence Model Card */}
              {result.learned_temporal_prediction && (
                <Card>
                  <CardHeader className="pb-2">
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-xs font-semibold uppercase tracking-wider text-secondaryText flex items-center gap-1.5">
                        <Activity className="w-4 h-4 text-accent" />
                        Deep Sequence Model (PyTorch BiGRU + Attention)
                      </CardTitle>
                      <Badge variant="mono">
                        {result.learned_temporal_prediction.model_name}
                      </Badge>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    <div className="flex items-center justify-between text-xs p-2.5 rounded bg-subtle border border-borderSubtle font-mono">
                      <div>
                        <span className="text-mutedText">Architecture: </span>
                        <span className="text-primaryText">{result.learned_temporal_prediction.architecture}</span>
                      </div>
                      <div>
                        <span className="text-mutedText">Sequence Class: </span>
                        <span className="font-bold text-accent">
                          {result.learned_temporal_prediction.predicted_class} ({(result.learned_temporal_prediction.confidence * 100).toFixed(1)}%)
                        </span>
                      </div>
                    </div>

                    {/* Frame Attention Weight Distribution */}
                    <div>
                      <div className="flex justify-between text-[11px] text-mutedText mb-1 font-mono">
                        <span>Temporal Attention Weights (Per Sampled Frame):</span>
                        <span>Attention highlights anomalous transition moments</span>
                      </div>
                      <div className="flex items-end gap-1 h-12 p-1.5 rounded bg-subtle border border-borderSubtle">
                        {result.learned_temporal_prediction.attention_weights.map((att, idx) => (
                          <div
                            key={idx}
                            className="flex-1 bg-accent/80 hover:bg-accent rounded-sm transition-all"
                            style={{ height: `${Math.max(10, att * 200)}%` }}
                            title={`Frame ${idx}: Attention ${(att * 100).toFixed(1)}%`}
                          />
                        ))}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Temporal Divergence SVG Graph Card */}
              <Card>
                <CardHeader className="pb-2">
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-xs font-semibold uppercase tracking-wider text-secondaryText flex items-center gap-1.5">
                      <Sliders className="w-4 h-4 text-accent" />
                      Inter-Frame Manifold Drift Curve: Δ(t) = 1 - cos(f_t, f_t₋₁)
                    </CardTitle>
                    <span className="text-[11px] text-mutedText font-mono">
                      Threshold: 0.2800
                    </span>
                  </div>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div className="h-28 w-full p-2 rounded bg-subtle border border-borderSubtle relative">
                    <svg className="w-full h-full overflow-visible" viewBox="0 0 400 80" preserveAspectRatio="none">
                      {/* Threshold line */}
                      <line
                        x1="0"
                        y1={80 - 0.28 * 140}
                        x2="400"
                        y2={80 - 0.28 * 140}
                        stroke="rgba(244, 63, 94, 0.5)"
                        strokeDasharray="4 3"
                        strokeWidth="1.5"
                      />
                      {/* Polyline of divergences */}
                      {result.frame_timeline.length > 1 && (
                        <polyline
                          fill="none"
                          stroke="rgb(143, 162, 138)"
                          strokeWidth="2.5"
                          points={result.frame_timeline
                            .map((f, i) => {
                              const x = (i / (result.frame_timeline.length - 1)) * 400;
                              const y = Math.max(5, 80 - f.temporal_divergence * 140);
                              return `${x},${y}`;
                            })
                            .join(" ")}
                        />
                      )}
                      {/* Data dots */}
                      {result.frame_timeline.map((f, i) => {
                        const x = (i / Math.max(1, result.frame_timeline.length - 1)) * 400;
                        const y = Math.max(5, 80 - f.temporal_divergence * 140);
                        const isAnom = f.is_anomaly || f.temporal_divergence > 0.28;
                        return (
                          <circle
                            key={i}
                            cx={x}
                            cy={y}
                            r={isAnom ? 4 : 2.5}
                            fill={isAnom ? "rgb(244, 63, 94)" : "rgb(200, 169, 107)"}
                            className="cursor-pointer"
                            onClick={() => setSelectedFrame(f)}
                          />
                        );
                      })}
                    </svg>
                  </div>
                  <p className="text-[10px] text-mutedText font-mono">
                    Red dashed line denotes 0.28 cosine divergence tampering boundary. Dots mark sampled keyframe intervals.
                  </p>
                </CardContent>
              </Card>

              {/* Detected Anomalous Segments Table */}
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-xs font-semibold uppercase tracking-wider text-secondaryText">
                    Localized Anomalous Segments ({result.detected_anomalous_segments.length})
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {result.detected_anomalous_segments.length === 0 ? (
                    <p className="text-xs text-mutedText p-3 rounded bg-subtle font-mono text-center">
                      Zero high-divergence anomaly segments localized across sequence duration.
                    </p>
                  ) : (
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead className="text-[11px]">Segment</TableHead>
                          <TableHead className="text-[11px]">Time Span</TableHead>
                          <TableHead className="text-[11px]">Frame Span</TableHead>
                          <TableHead className="text-[11px]">Peak Drift</TableHead>
                          <TableHead className="text-[11px]">Anomaly Type</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {result.detected_anomalous_segments.map((seg) => (
                          <TableRow key={seg.segment_id}>
                            <TableCell className="font-mono text-xs font-semibold text-primaryText">
                              {seg.segment_id}
                            </TableCell>
                            <TableCell className="font-mono text-xs">
                              {seg.start_seconds.toFixed(2)}s - {seg.end_seconds.toFixed(2)}s
                            </TableCell>
                            <TableCell className="font-mono text-xs">
                              #{seg.start_frame} - #{seg.end_frame}
                            </TableCell>
                            <TableCell className="font-mono text-xs font-bold text-rose-400">
                              {seg.peak_temporal_divergence.toFixed(4)}
                            </TableCell>
                            <TableCell>
                              <Badge variant={seg.peak_temporal_divergence > 0.35 ? "danger" : "warning"}>
                                {seg.anomaly_type}
                              </Badge>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  )}
                </CardContent>
              </Card>

              {/* Export Button */}
              <div className="flex justify-end pt-2">
                <Button variant="outline" size="sm" onClick={handleDownloadJSON} className="gap-2 text-xs">
                  <Download className="w-3.5 h-3.5" />
                  Download Full Forensics Dossier (JSON)
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
