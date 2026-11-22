"use client";

import React, { useState, useEffect, useMemo } from "react";
import Link from "next/link";
import {
  FileImage,
  Video,
  ArrowRight,
  Cpu,
  Layers,
  Atom,
  Clock,
  Activity,
  Database,
  ChevronDown,
  ChevronUp,
  FlaskConical,
  ServerOff,
  Sparkles,
  BarChart3,
  Server,
  TrendingUp,
  PieChart as PieChartIcon,
} from "lucide-react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { MetricCard } from "@/components/ui/metric-card";
import { EmptyState } from "@/components/ui/empty-state";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/table";
import { PipelineFlowVisualizer } from "@/components/forensics/PipelineFlowVisualizer";
import { QuantumHeroVisual } from "@/components/forensics/QuantumHeroVisual";
import { useHistory } from "@/context/HistoryContext";
import { useAuth } from "@/context/AuthContext";

interface HealthData {
  status: string;
  version: string;
  database?: {
    engine: string;
    state: "connected" | "disconnected" | "unavailable";
    connected: boolean;
    database_name: string | null;
  };
  hardware?: {
    device: string;
    device_name?: string;
    cuda_available?: boolean;
    vram_gb?: number | null;
    cpu_threads: number;
    ram_total_gb: number;
    ram_available_gb: number;
  };
  scientific_subsystems?: {
    classical_vision?: { model: string; native_dimension: number; status: string };
    compression_pca?: { d4_artifact_ready: boolean; d8_artifact_ready: boolean; status: string };
    quantum_simulation?: { backend: string; ansatz: string; status: string };
  };
}

export default function OverviewPage() {
  const { records, persistenceMode } = useHistory();
  const { user, status: authStatus } = useAuth();
  const [health, setHealth] = useState<HealthData | null>(null);
  const [loadingHealth, setLoadingHealth] = useState(true);
  const [showTelemetryDetails, setShowTelemetryDetails] = useState(false);
  const [datasetCount, setDatasetCount] = useState<number>(1);

  useEffect(() => {
    let isMounted = true;
    fetch("/api/health", { cache: "no-store" })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (isMounted && data) setHealth(data);
      })
      .catch(() => {})
      .finally(() => {
        if (isMounted) setLoadingHealth(false);
      });

    // Fetch registered datasets count
    fetch("/api/datasets", { cache: "no-store" })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (isMounted && data?.datasets && Array.isArray(data.datasets)) {
          setDatasetCount(data.datasets.length);
        }
      })
      .catch(() => {});

    return () => {
      isMounted = false;
    };
  }, []);

  const isOperational = health?.status === "healthy";
  const imageCount = records.filter((r) => r.mediaType === "image").length;
  const videoCount = records.filter((r) => r.mediaType === "video").length;
  const dbConnected = Boolean(health?.database?.connected);
  const dbState = health?.database?.state || "disconnected";

  // Data processing for Recharts
  const activityTrendData = useMemo(() => {
    if (records.length === 0) {
      return [
        { label: "T-4", analyses: 0 },
        { label: "T-3", analyses: 0 },
        { label: "T-2", analyses: 0 },
        { label: "T-1", analyses: 0 },
        { label: "Now", analyses: 0 },
      ];
    }
    // Take chronological records or reverse slice
    const chronological = [...records].reverse();
    return chronological.map((rec, index) => ({
      label: `#${index + 1}`,
      anomalyScore: rec.anomalyScore ? parseFloat(rec.anomalyScore.toFixed(3)) : 0.05,
      analyses: index + 1,
    }));
  }, [records]);

  const mediaDistributionData = useMemo(() => {
    const total = records.length;
    if (total === 0) {
      return [
        { name: "Image Forensics", value: 1, color: "#167D8D", empty: true },
        { name: "Video Forensics", value: 0, color: "#B9E4E8", empty: true },
      ];
    }
    return [
      { name: "Image Forensics", value: imageCount, color: "#167D8D", empty: false },
      { name: "Video Forensics", value: videoCount, color: "#B9E4E8", empty: false },
    ];
  }, [records, imageCount, videoCount]);

  return (
    <div className="space-y-8 max-w-7xl mx-auto pb-10">
      {/* =========================================================================
          SECTION A: DEEP OCEAN LIQUID MORPHISM HERO
          ========================================================================= */}
      <div className="rounded-3xl p-6 sm:p-10 relative overflow-hidden bg-gradient-to-br from-white/90 via-white/80 to-[#B9E4E8]/20 dark:from-[#0C253B]/90 dark:via-[#0C253B]/70 dark:to-[#071B2B] backdrop-blur-xl border border-[#B9E4E8]/40 dark:border-[#143954] shadow-xl">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          {/* Left Hero Column: Identity & Actions */}
          <div className="lg:col-span-7 space-y-5 z-10">
            <div className="flex flex-wrap items-center gap-2.5">
              <Badge variant="teal" className="text-xs uppercase font-mono tracking-wider px-2.5 py-1">
                HYBRID SCIENTIFIC WORKSTATION
              </Badge>
              <Badge variant={isOperational ? "teal" : "warning"} dot dotColor={isOperational ? "teal" : "amber"}>
                {loadingHealth ? "Probing Gateway..." : isOperational ? "FastAPI Operational" : "Degraded Engine"}
              </Badge>
              <Badge variant={dbConnected ? "teal" : "warning"}>
                {dbConnected ? "MongoDB Active" : "Stateless Mode"}
              </Badge>
            </div>

            <div className="space-y-2">
              <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-[#071B2B] dark:text-[#EEEEEE] leading-tight">
                Quantum Media Forensics & Authenticity Platform
              </h1>
              <p className="text-sm sm:text-base text-[#1C3D52] dark:text-[#B9E4E8]/90 leading-relaxed max-w-2xl font-sans">
                {authStatus === "authenticated" && user
                  ? `Welcome back, ${user.full_name || user.email}. Rigorous media forensics evaluating ViT-B/16 latent projections, calibrated PCA compression, and PennyLane VQC statevector observables with verifiable telemetry.`
                  : "Rigorous media forensics evaluating ViT-B/16 latent projections, calibrated PCA compression, and PennyLane VQC statevector observables on deterministic CPU simulators."}
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3 pt-2">
              <Link href="/analyze">
                <Button
                  variant="default"
                  size="lg"
                  className="gap-2 bg-[#167D8D] hover:bg-[#11626F] text-white shadow-md text-sm px-5 h-10"
                >
                  <FileImage className="w-4 h-4" />
                  <span>Start New Analysis</span>
                </Button>
              </Link>
              <Link href="/history">
                <Button
                  variant="outline"
                  size="lg"
                  className="gap-2 text-[#071B2B] dark:text-[#EEEEEE] text-sm px-5 h-10"
                >
                  <Clock className="w-4 h-4 text-[#167D8D]" />
                  <span>View Research History</span>
                </Button>
              </Link>
              <Link href="/quantum">
                <Button
                  variant="secondary"
                  size="lg"
                  className="gap-2 font-mono text-xs px-4 h-10"
                >
                  <Atom className="w-4 h-4 text-[#167D8D]" />
                  <span>Quantum Lab</span>
                </Button>
              </Link>
            </div>
          </div>

          {/* Right Hero Column: Layered Fluid Quantum Visual */}
          <div className="lg:col-span-5 flex justify-center lg:justify-end z-0">
            <QuantumHeroVisual />
          </div>
        </div>
      </div>

      {/* =========================================================================
          SECTION B: RESEARCH KPI ROW (5 CARDS — ACTUAL EMPIRICAL DATA)
          ========================================================================= */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
        <MetricCard
          variant="elevated"
          accent="teal"
          label="Total Analyses"
          value={records.length}
          hint={persistenceMode === "mongodb" ? "Persisted in MongoDB" : "Local browser ledger"}
          icon={<Activity className="w-5 h-5" />}
        />
        <MetricCard
          variant="default"
          accent="navy"
          label="Images Analyzed"
          value={imageCount}
          hint="ViT-B/16 + PCA d=4/8"
          icon={<FileImage className="w-5 h-5" />}
        />
        <MetricCard
          variant="default"
          accent="aqua"
          label="Videos Analyzed"
          value={videoCount}
          hint="BiGRU Sequence Model"
          icon={<Video className="w-5 h-5" />}
        />
        <MetricCard
          variant="default"
          accent="teal"
          label="Experiments"
          value={records.length > 0 ? "Active" : "Ready"}
          hint="Calibration & Baselines"
          icon={<FlaskConical className="w-5 h-5" />}
        />
        <MetricCard
          variant="default"
          accent="aqua"
          label="Datasets"
          value={datasetCount}
          hint="Synthetic & Real Benchmarks"
          icon={<Database className="w-5 h-5" />}
        />
      </div>

      {/* =========================================================================
          SECTION C: FORENSICS PIPELINE FLOW
          ========================================================================= */}
      <Card variant="default">
        <CardHeader className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 gap-2">
          <div>
            <CardTitle className="flex items-center gap-2.5 text-base sm:text-lg">
              <Layers className="w-5 h-5 text-[#167D8D]" />
              Forensic Analysis Pipeline Flow
            </CardTitle>
            <CardDescription className="text-xs sm:text-sm">
              Media Ingestion → ViT-B/16 (768-dim) → PCA Compression (d=4/8) → Calibrated Angle Encoding → VQC Simulator → Pauli-Z Measurement → Hybrid Verdict
            </CardDescription>
          </div>
          <button
            type="button"
            onClick={() => setShowTelemetryDetails((s) => !s)}
            className="inline-flex items-center gap-1.5 text-xs font-mono text-[#436B84] dark:text-[#7FAABF] hover:text-[#167D8D] cursor-pointer transition-colors"
          >
            <span>{showTelemetryDetails ? "Hide Subsystems" : "Inspect Subsystems"}</span>
            {showTelemetryDetails ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
        </CardHeader>
        <CardContent className="space-y-5">
          <PipelineFlowVisualizer />

          {showTelemetryDetails && (
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-4 border-t border-[#D5DFE6] dark:border-[#143954]">
              <div className="bg-[#F8FAFC] dark:bg-[#092033] rounded-xl p-4 text-xs font-mono space-y-1.5 border border-[#D5DFE6] dark:border-[#143954]">
                <div className="text-[#436B84] dark:text-[#7FAABF] uppercase text-[10px] tracking-wider font-semibold">
                  Classical Vision Backbone
                </div>
                <div className="text-[#071B2B] dark:text-[#EEEEEE] font-bold text-sm">
                  {health?.scientific_subsystems?.classical_vision?.model || "vit_b_16"} (768-dim native)
                </div>
                <div className="text-[11px] text-[#436B84] dark:text-[#7FAABF]">
                  Weights: IMAGENET1K_V1 • eval() frozen
                </div>
              </div>

              <div className="bg-[#F8FAFC] dark:bg-[#092033] rounded-xl p-4 text-xs font-mono space-y-1.5 border border-[#D5DFE6] dark:border-[#143954]">
                <div className="text-[#436B84] dark:text-[#7FAABF] uppercase text-[10px] tracking-wider font-semibold">
                  Manifold Reducer (PCA)
                </div>
                <div className="text-[#071B2B] dark:text-[#EEEEEE] font-bold text-sm">
                  d=4: {health?.scientific_subsystems?.compression_pca?.d4_artifact_ready ? "Ready" : "Pending"} • d=8:{" "}
                  {health?.scientific_subsystems?.compression_pca?.d8_artifact_ready ? "Ready" : "Pending"}
                </div>
                <div className="text-[11px] text-[#436B84] dark:text-[#7FAABF]">
                  Calibrated arctan rotation angle mapper
                </div>
              </div>

              <div className="bg-[#F8FAFC] dark:bg-[#092033] rounded-xl p-4 text-xs font-mono space-y-1.5 border border-[#D5DFE6] dark:border-[#143954]">
                <div className="text-[#436B84] dark:text-[#7FAABF] uppercase text-[10px] tracking-wider font-semibold">
                  Host Execution Compute
                </div>
                <div className="text-[#071B2B] dark:text-[#EEEEEE] font-bold text-sm">
                  {health?.hardware?.device?.toUpperCase() || "CPU"} ({health?.hardware?.cpu_threads || 12} threads)
                </div>
                <div className="text-[11px] text-[#436B84] dark:text-[#7FAABF]">
                  {health?.hardware?.ram_available_gb ?? 0} GB free of {health?.hardware?.ram_total_gb ?? 0} GB
                </div>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* =========================================================================
          SECTION D: MANDATORY ANALYTICS OVERVIEW WITH RECHARTS
          ========================================================================= */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Analytics Left: Forensic Anomaly & Activity Trend LineChart */}
        <Card variant="default" className="lg:col-span-7">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <div>
              <CardTitle className="flex items-center gap-2 text-base">
                <TrendingUp className="w-5 h-5 text-[#167D8D]" />
                Forensic Activity & Telemetry Trend
              </CardTitle>
              <CardDescription className="text-xs">
                Sequential execution volume and recorded anomaly scores across test specimens
              </CardDescription>
            </div>
            <Badge variant="teal" className="text-[11px] font-mono">
              {records.length} Records
            </Badge>
          </CardHeader>
          <CardContent className="pt-4">
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={activityTrendData} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
                  <XAxis
                    dataKey="label"
                    stroke="#436B84"
                    fontSize={11}
                    tickLine={false}
                    axisLine={{ stroke: "#D5DFE6" }}
                  />
                  <YAxis
                    stroke="#436B84"
                    fontSize={11}
                    tickLine={false}
                    axisLine={{ stroke: "#D5DFE6" }}
                    domain={[0, "auto"]}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#071B2B",
                      borderColor: "#167D8D",
                      color: "#EEEEEE",
                      borderRadius: "8px",
                      fontSize: "12px",
                      boxShadow: "0 10px 25px -5px rgba(0,0,0,0.3)",
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="analyses"
                    stroke="#167D8D"
                    strokeWidth={3}
                    dot={{ fill: "#167D8D", r: 4 }}
                    activeDot={{ r: 6, fill: "#B9E4E8" }}
                    name="Analysis Sequence"
                  />
                  {records.length > 0 && (
                    <Line
                      type="monotone"
                      dataKey="anomalyScore"
                      stroke="#B9E4E8"
                      strokeWidth={2}
                      strokeDasharray="4 4"
                      dot={{ fill: "#B9E4E8", r: 3 }}
                      name="Anomaly Score"
                    />
                  )}
                </LineChart>
              </ResponsiveContainer>
            </div>
            <div className="flex items-center justify-between pt-3 border-t border-[#D5DFE6] dark:border-[#143954] text-xs font-mono text-[#436B84] dark:text-[#7FAABF]">
              <div className="flex items-center gap-2">
                <span className="w-3 h-3 rounded-full bg-[#167D8D]" />
                <span>Analyses Logged</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3 h-1.5 bg-[#B9E4E8]" />
                <span>Anomaly Score (d=4/8)</span>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Analytics Right: Media Breakdown Donut Chart */}
        <Card variant="default" className="lg:col-span-5">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <div>
              <CardTitle className="flex items-center gap-2 text-base">
                <PieChartIcon className="w-5 h-5 text-[#167D8D]" />
                Media Corpus Distribution
              </CardTitle>
              <CardDescription className="text-xs">
                Specimen breakdown between image and video sequences
              </CardDescription>
            </div>
          </CardHeader>
          <CardContent className="pt-4 flex flex-col justify-between h-[calc(100%-4rem)]">
            <div className="h-48 w-full flex items-center justify-center">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={mediaDistributionData}
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={80}
                    paddingAngle={records.length > 0 ? 5 : 0}
                    dataKey="value"
                  >
                    {mediaDistributionData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} stroke="#071B2B" strokeWidth={1} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#071B2B",
                      borderColor: "#167D8D",
                      color: "#EEEEEE",
                      borderRadius: "8px",
                      fontSize: "12px",
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>

            <div className="space-y-2 pt-2 border-t border-[#D5DFE6] dark:border-[#143954]">
              <div className="flex items-center justify-between text-xs font-mono">
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-md bg-[#167D8D]" />
                  <span className="text-[#071B2B] dark:text-[#EEEEEE]">Image Forensics</span>
                </div>
                <span className="font-bold text-[#167D8D]">{imageCount}</span>
              </div>
              <div className="flex items-center justify-between text-xs font-mono">
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-md bg-[#B9E4E8]" />
                  <span className="text-[#071B2B] dark:text-[#EEEEEE]">Video Forensics</span>
                </div>
                <span className="font-bold text-[#167D8D]">{videoCount}</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* =========================================================================
          SECTION E: RECENT ANALYSIS ACTIVITY TABLE
          ========================================================================= */}
      <Card variant="default">
        <CardHeader className="flex flex-row items-center justify-between pb-3">
          <div>
            <CardTitle className="flex items-center gap-2 text-base">
              <Clock className="w-5 h-5 text-[#167D8D]" />
              Recent Analysis Activity
            </CardTitle>
            <CardDescription className="text-xs">
              Live ledger of recently evaluated media artifacts with exact forensic scores
            </CardDescription>
          </div>
          <Link
            href="/history"
            className="text-xs font-mono text-[#167D8D] hover:underline inline-flex items-center gap-1 font-semibold"
          >
            <span>Full Ledger</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </CardHeader>
        <CardContent className="p-0 overflow-x-auto">
          {records.length > 0 ? (
            <Table>
              <TableHeader>
                <TableRow className="border-b border-[#D5DFE6] dark:border-[#143954]">
                  <TableHead className="text-xs font-mono">Timestamp</TableHead>
                  <TableHead className="text-xs font-mono">File Name</TableHead>
                  <TableHead className="text-xs font-mono">Media</TableHead>
                  <TableHead className="text-xs font-mono">Register</TableHead>
                  <TableHead className="text-xs font-mono">Anomaly</TableHead>
                  <TableHead className="text-xs font-mono">Verdict</TableHead>
                  <TableHead className="text-xs font-mono text-right">Action</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {records.slice(0, 5).map((rec) => (
                  <TableRow key={rec.id} className="hover:bg-[#F8FAFC] dark:hover:bg-[#0C253B]">
                    <TableCell className="font-mono text-xs text-[#436B84] dark:text-[#7FAABF] whitespace-nowrap py-3.5">
                      {new Date(rec.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" })}
                    </TableCell>
                    <TableCell className="font-medium text-[#071B2B] dark:text-[#EEEEEE] max-w-[200px] truncate py-3.5" title={rec.fileName}>
                      {rec.fileName}
                    </TableCell>
                    <TableCell className="font-mono text-xs uppercase py-3.5">{rec.mediaType}</TableCell>
                    <TableCell className="font-mono text-xs py-3.5">d={rec.targetDim}</TableCell>
                    <TableCell className="font-mono text-xs font-bold text-[#167D8D] py-3.5">
                      {rec.anomalyScore?.toFixed(3) ?? "N/A"}
                    </TableCell>
                    <TableCell className="py-3.5">
                      <Badge variant="teal" className="text-xs">
                        {rec.classificationLabel}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right py-3.5">
                      <Link href={`/report/${rec.id}`}>
                        <Button variant="ghost" size="sm" className="h-7 text-xs text-[#167D8D]">
                          Report
                        </Button>
                      </Link>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          ) : (
            <div className="p-6">
              <EmptyState
                icon={<Clock className="w-8 h-8 text-[#167D8D]" />}
                title="No Analysis Activity Yet"
                description="Ingest an image or video specimen in the forensics workstation to begin populating your forensic ledger with verified metrics."
                action={
                  <Link href="/analyze">
                    <Button size="sm" className="bg-[#167D8D] text-white">
                      Launch First Analysis
                    </Button>
                  </Link>
                }
              />
            </div>
          )}
        </CardContent>
      </Card>

      {/* =========================================================================
          SECTION F: STRICT SYSTEM & QUANTUM HARDWARE STATUS
          ========================================================================= */}
      <Card variant="elevated">
        <CardHeader className="flex flex-row items-center justify-between pb-3">
          <div>
            <CardTitle className="flex items-center gap-2.5 text-base sm:text-lg">
              <Server className="w-5 h-5 text-[#167D8D]" />
              System Readiness & Quantum Engine Status
            </CardTitle>
            <CardDescription className="text-xs sm:text-sm">
              Explicit separation of local CPU statevector simulators from physical quantum processing units (QPUs).
            </CardDescription>
          </div>
          <Link href="/quantum">
            <Button variant="outline" size="sm" className="gap-1.5 text-xs">
              <span>Quantum Lab</span>
              <ArrowRight className="w-3.5 h-3.5 text-[#167D8D]" />
            </Button>
          </Link>
        </CardHeader>
        <CardContent className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          {/* 1. FastAPI Gateway */}
          <div className="bg-[#F8FAFC] dark:bg-[#0C253B] rounded-xl p-4 space-y-1.5 border border-[#D5DFE6] dark:border-[#143954]">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-[#071B2B] dark:text-[#EEEEEE]">FastAPI Gateway</span>
              <Badge variant={isOperational ? "teal" : "danger"} className="text-[10px]">
                {isOperational ? "HEALTHY" : "OFFLINE"}
              </Badge>
            </div>
            <p className="text-[11px] font-mono text-[#436B84] dark:text-[#7FAABF]">Port 8000 • SlowAPI Throttled</p>
          </div>

          {/* 2. MongoDB Status */}
          <div className="bg-[#F8FAFC] dark:bg-[#0C253B] rounded-xl p-4 space-y-1.5 border border-[#D5DFE6] dark:border-[#143954]">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-[#071B2B] dark:text-[#EEEEEE]">MongoDB Persistence</span>
              <Badge variant={dbConnected ? "teal" : "warning"} className="text-[10px]">
                {dbState.toUpperCase()}
              </Badge>
            </div>
            <p className="text-[11px] font-mono text-[#436B84] dark:text-[#7FAABF]">
              {dbConnected ? "qveritas_db (8 Collections)" : "Stateless Mode (No DB)"}
            </p>
          </div>

          {/* 3. PennyLane Simulator */}
          <div className="bg-[#F8FAFC] dark:bg-[#0C253B] rounded-xl p-4 space-y-1.5 border border-[#D5DFE6] dark:border-[#143954]">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-[#071B2B] dark:text-[#EEEEEE]">PennyLane Simulator</span>
              <Badge variant="teal" className="text-[10px]">ACTIVE</Badge>
            </div>
            <p className="text-[11px] font-mono text-[#436B84] dark:text-[#7FAABF]">default.qubit • CPU Statevector</p>
          </div>

          {/* 4. Qiskit Aer Simulator */}
          <div className="bg-[#F8FAFC] dark:bg-[#0C253B] rounded-xl p-4 space-y-1.5 border border-[#D5DFE6] dark:border-[#143954]">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-[#071B2B] dark:text-[#EEEEEE]">Qiskit Aer Simulator</span>
              <Badge variant="teal" className="text-[10px]">BENCHMARK</Badge>
            </div>
            <p className="text-[11px] font-mono text-[#436B84] dark:text-[#7FAABF]">AerSimulator • CPU Statevector</p>
          </div>

          {/* 5. Physical QPU Hardware */}
          <div className="bg-[#F8FAFC] dark:bg-[#0C253B] rounded-xl p-4 space-y-1.5 border border-[#D5DFE6] dark:border-[#143954]">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-[#071B2B] dark:text-[#EEEEEE]">Physical QPU</span>
              <Badge variant="warning" className="text-[10px]">NOT CONFIGURED</Badge>
            </div>
            <p className="text-[11px] font-mono text-[#436B84] dark:text-[#7FAABF] flex items-center gap-1">
              <ServerOff className="w-3.5 h-3.5" /> Zero QPU Credentials
            </p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
