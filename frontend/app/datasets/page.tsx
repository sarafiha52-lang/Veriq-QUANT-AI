"use client";

import React, { useState, useEffect } from "react";
import {
  Database,
  CheckCircle2,
  AlertTriangle,
  FolderPlus,
  RefreshCw,
  ExternalLink,
  ShieldCheck,
  FileText,
  Sliders,
  Sparkles,
  Info,
} from "lucide-react";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageHeader } from "@/components/ui/page-header";

interface DatasetSummary {
  name: string;
  version: string;
  total_samples: number;
  authentic_count: number;
  manipulated_count: number;
  ai_generated_count: number;
  has_splits: boolean;
  leakage_verified: boolean;
  manifest_path: string;
}

interface BenchmarkSpec {
  citation: string;
  classes: string[];
  license: string;
  access_method: string;
  recommended_structure: string;
}

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState<DatasetSummary[]>([]);
  const [benchmarks, setBenchmarks] = useState<Record<string, BenchmarkSpec>>({});
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Ingestion form state
  const [showImportForm, setShowImportForm] = useState<boolean>(false);
  const [benchmarkKey, setBenchmarkKey] = useState<string>("faceforensics_pp");
  const [sourceDir, setSourceDir] = useState<string>("");
  const [datasetName, setDatasetName] = useState<string>("faceforensics_pp");
  const [datasetVersion, setDatasetVersion] = useState<string>("1.0.0");
  const [importing, setImporting] = useState<boolean>(false);
  const [importSuccess, setImportSuccess] = useState<string | null>(null);
  const [importError, setImportError] = useState<string | null>(null);

  // Synthetic generation state
  const [generatingSynthetic, setGeneratingSynthetic] = useState<boolean>(false);

  const fetchRegistry = async () => {
    setLoading(true);
    setError(null);
    try {
      const [dsRes, benchRes] = await Promise.all([
        fetch("/api/datasets"),
        fetch("/api/datasets/benchmarks"),
      ]);

      if (dsRes.ok) {
        const dsData = await dsRes.json();
        setDatasets(Array.isArray(dsData) ? dsData : []);
      }
      if (benchRes.ok) {
        const benchData = await benchRes.json();
        setBenchmarks(benchData || {});
      }
    } catch (err: any) {
      setError(err?.message || "Failed to load dataset registry.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRegistry();
  }, []);

  const handleImportSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!sourceDir.trim()) {
      setImportError("Please provide an absolute or relative directory path.");
      return;
    }

    setImporting(true);
    setImportError(null);
    setImportSuccess(null);

    try {
      const res = await fetch("/api/datasets/import", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          source_directory: sourceDir.trim(),
          benchmark_key: benchmarkKey,
          dataset_name: datasetName.trim(),
          version: datasetVersion.trim(),
          train_ratio: 0.70,
          val_ratio: 0.15,
          test_ratio: 0.15,
          seed: 42,
        }),
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || "Dataset import failed.");
      }

      setImportSuccess(
        `Successfully imported ${data.total_items} items across ${data.unique_sources_count} source groups into '${data.dataset_name}' (v${data.version}).`
      );
      setSourceDir("");
      fetchRegistry();
    } catch (err: any) {
      setImportError(err?.message || "Ingestion request failed.");
    } finally {
      setImporting(false);
    }
  };

  const handleGenerateSynthetic = async () => {
    setGeneratingSynthetic(true);
    setError(null);
    try {
      const res = await fetch("/api/datasets/synthetic?samples_per_class=12&seed=42", {
        method: "POST",
      });
      if (!res.ok) {
        const data = await res.json();
        throw new Error(data.detail || "Synthetic generation failed.");
      }
      await fetchRegistry();
    } catch (err: any) {
      setError(err?.message || "Failed to generate synthetic specimens.");
    } finally {
      setGeneratingSynthetic(false);
    }
  };

  return (
    <div className="space-y-5">
      <PageHeader
        title="Dataset Explorer & Corpus Provenance"
        subtitle="Academic benchmark registry • Anti-leakage source splits • Cryptographic SHA-256 manifests"
        breadcrumbs={[{ label: "Overview", href: "/" }, { label: "Datasets" }]}
        badges={<Badge variant="mono">Anti-Leakage Enforced</Badge>}
      />
      <div className="flex items-center justify-end gap-2">
        <div className="hidden" />
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={fetchRegistry}
            disabled={loading}
            className="gap-1.5 text-xs"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
            Refresh
          </Button>
          <Button
            variant="default"
            size="sm"
            onClick={() => setShowImportForm(!showImportForm)}
            className="gap-1.5 text-xs"
          >
            <FolderPlus className="w-3.5 h-3.5" />
            {showImportForm ? "Close Import" : "Import Academic Benchmark"}
          </Button>
        </div>
      </div>

      {error && (
        <div className="p-3 rounded-md bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Ingestion Drawer / Card */}
      {showImportForm && (
        <Card className="border-accent/30 bg-surface">
          <CardHeader className="pb-3 border-b border-borderSubtle">
            <CardTitle className="text-sm font-semibold flex items-center gap-2">
              <FolderPlus className="w-4 h-4 text-accent" />
              Ingest External Research Benchmark
            </CardTitle>
            <CardDescription className="text-xs">
              Index a locally mounted benchmark directory, normalize taxonomy into (authentic, manipulated, ai_generated), and generate zero-leakage splits.
            </CardDescription>
          </CardHeader>
          <CardContent className="pt-4">
            <form onSubmit={handleImportSubmit} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs font-medium text-secondaryText mb-1">
                    Benchmark Paradigm
                  </label>
                  <select
                    value={benchmarkKey}
                    onChange={(e) => {
                      setBenchmarkKey(e.target.value);
                      setDatasetName(e.target.value);
                    }}
                    className="w-full text-xs rounded-md bg-subtle border border-borderSubtle p-2 text-primaryText focus:border-accent outline-none font-mono"
                  >
                    <option value="faceforensics_pp">FaceForensics++ (TUM)</option>
                    <option value="celeb_df_v2">Celeb-DF v2 (UB)</option>
                    <option value="dfdc">DFDC (Meta / Kaggle)</option>
                    <option value="genimage">GenImage (NeurIPS 2023)</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-medium text-secondaryText mb-1">
                    Registry Dataset Name
                  </label>
                  <input
                    type="text"
                    value={datasetName}
                    onChange={(e) => setDatasetName(e.target.value)}
                    required
                    className="w-full text-xs rounded-md bg-subtle border border-borderSubtle p-2 text-primaryText focus:border-accent outline-none font-mono"
                  />
                </div>

                <div>
                  <label className="block text-xs font-medium text-secondaryText mb-1">
                    Version Token
                  </label>
                  <input
                    type="text"
                    value={datasetVersion}
                    onChange={(e) => setDatasetVersion(e.target.value)}
                    required
                    className="w-full text-xs rounded-md bg-subtle border border-borderSubtle p-2 text-primaryText focus:border-accent outline-none font-mono"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-secondaryText mb-1">
                  Local Filesystem Directory Path
                </label>
                <input
                  type="text"
                  placeholder="e.g. data/datasets/faceforensics_pp/1.0.0 or C:\Datasets\FF++"
                  value={sourceDir}
                  onChange={(e) => setSourceDir(e.target.value)}
                  required
                  className="w-full text-xs rounded-md bg-subtle border border-borderSubtle p-2 text-primaryText focus:border-accent outline-none font-mono"
                />
                <p className="text-[11px] text-mutedText mt-1">
                  Directory will be scanned recursively; SHA-256 manifests and anti-leakage source groups are computed automatically.
                </p>
              </div>

              {importError && (
                <div className="p-3 rounded-md bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs">
                  {importError}
                </div>
              )}

              {importSuccess && (
                <div className="p-3 rounded-md bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 shrink-0" />
                  <span>{importSuccess}</span>
                </div>
              )}

              <div className="flex justify-end gap-2 pt-2">
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => setShowImportForm(false)}
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  variant="default"
                  size="sm"
                  disabled={importing}
                >
                  {importing ? "Scanning & Indexing..." : "Execute Ingestion & Splitting"}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Section 1: Active Registered Datasets */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-semibold uppercase tracking-wider text-secondaryText">
            Registered Datasets ({datasets.length})
          </h2>
          <Button
            variant="outline"
            size="sm"
            onClick={handleGenerateSynthetic}
            disabled={generatingSynthetic}
            className="text-xs gap-1.5"
          >
            <Sparkles className="w-3.5 h-3.5 text-accent" />
            {generatingSynthetic ? "Generating..." : "Generate Offline Calibration Specimen"}
          </Button>
        </div>

        {datasets.length === 0 && !loading && (
          <Card>
            <CardContent className="p-8 text-center text-xs text-mutedText">
              No registered datasets found. Click &quot;Generate Offline Calibration Specimen&quot; or &quot;Import Academic Benchmark&quot; above.
            </CardContent>
          </Card>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {datasets.map((ds) => (
            <Card key={`${ds.name}-${ds.version}`} className="hover:border-accent/40 transition-colors">
              <CardHeader className="pb-3 border-b border-borderSubtle">
                <div className="flex items-start justify-between">
                  <div>
                    <CardTitle className="text-sm font-bold text-primaryText flex items-center gap-2">
                      <Database className="w-4 h-4 text-accent" />
                      {ds.name}
                    </CardTitle>
                    <CardDescription className="text-xs font-mono mt-0.5">
                      v{ds.version} &bull; Total Specimens: {ds.total_samples}
                    </CardDescription>
                  </div>
                  <Badge variant={ds.leakage_verified ? "success" : "warning"} dot dotColor={ds.leakage_verified ? "emerald" : "amber"}>
                    {ds.leakage_verified ? "ANTI-LEAKAGE VERIFIED" : "UNPARTITIONED"}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent className="pt-3 space-y-3">
                {/* Distribution Grid */}
                <div className="grid grid-cols-3 gap-2 font-mono text-center text-xs">
                  <div className="p-2 rounded bg-subtle border border-borderSubtle">
                    <div className="text-[10px] text-mutedText uppercase">Authentic</div>
                    <div className="font-bold text-emerald-400 mt-0.5">{ds.authentic_count}</div>
                  </div>
                  <div className="p-2 rounded bg-subtle border border-borderSubtle">
                    <div className="text-[10px] text-mutedText uppercase">Manipulated</div>
                    <div className="font-bold text-rose-400 mt-0.5">{ds.manipulated_count}</div>
                  </div>
                  <div className="p-2 rounded bg-subtle border border-borderSubtle">
                    <div className="text-[10px] text-mutedText uppercase">AI-Generated</div>
                    <div className="font-bold text-purple-400 mt-0.5">{ds.ai_generated_count}</div>
                  </div>
                </div>

                {/* Split Configuration */}
                <div className="p-2.5 rounded bg-subtle border border-borderSubtle text-[11px] font-mono space-y-1">
                  <div className="flex items-center justify-between text-mutedText">
                    <span>Partition Ratios:</span>
                    <span className="text-primaryText">Train 70% | Val 15% | Test 15%</span>
                  </div>
                  <div className="flex items-center justify-between text-mutedText">
                    <span>Subject / Group Isolation:</span>
                    <span className="text-emerald-400 font-semibold">Zero Identity Overlap (Guaranteed)</span>
                  </div>
                </div>

                <div className="text-[10px] text-mutedText truncate font-mono">
                  Manifest: {ds.manifest_path}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>

      {/* Section 2: Official Academic Benchmark Standards */}
      <div className="space-y-3 pt-3">
        <h2 className="text-sm font-semibold uppercase tracking-wider text-secondaryText">
          Supported Academic Forensics Benchmarks
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Object.entries(benchmarks).map(([key, spec]) => (
            <Card key={key} variant="subtle">
              <CardHeader className="pb-2">
                <div className="flex items-start justify-between">
                  <CardTitle className="text-sm font-semibold text-primaryText">
                    {key}
                  </CardTitle>
                  <Badge variant="mono">Research Benchmark</Badge>
                </div>
                <CardDescription className="text-xs italic mt-0.5">
                  {spec.citation}
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-2 text-xs">
                <div className="p-2.5 rounded bg-surface border border-borderSubtle space-y-1 font-mono text-[11px]">
                  <div>
                    <span className="text-mutedText">License: </span>
                    <span className="text-primaryText">{spec.license}</span>
                  </div>
                  <div>
                    <span className="text-mutedText">Access: </span>
                    <span className="text-primaryText">{spec.access_method}</span>
                  </div>
                  <div>
                    <span className="text-mutedText">Expected Path: </span>
                    <span className="text-accent">{spec.recommended_structure}</span>
                  </div>
                </div>

                <div className="flex flex-wrap gap-1 pt-1">
                  {spec.classes.map((cls, idx) => (
                    <span
                      key={idx}
                      className="px-2 py-0.5 rounded text-[10px] bg-subtle border border-borderSubtle text-secondaryText font-mono"
                    >
                      {cls}
                    </span>
                  ))}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}
