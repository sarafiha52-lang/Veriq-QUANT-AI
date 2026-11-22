"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import { AnalysisResult } from "@/types/analysis";

export interface AnalysisRecord {
  id: string;
  timestamp: string;
  fileName: string;
  fileSizeBytes: number;
  mediaType: "image" | "video";
  dimensions: [number, number];
  targetDim: number;
  projectionApplied: boolean;
  classificationLabel: string;
  mahalanobisDistance: number;
  anomalyScore: number;
  quantumExecutionMs: number;
  totalMs: number;
  fullResult?: AnalysisResult;
}

export type HistoryPersistenceMode = "loading" | "mongodb" | "local_fallback";

interface HistoryContextType {
  records: AnalysisRecord[];
  persistenceMode: HistoryPersistenceMode;
  addRecord: (result: AnalysisResult) => void;
  clearHistory: () => void;
  removeRecord: (id: string) => void;
}

const HistoryContext = createContext<HistoryContextType | undefined>(undefined);

export const HistoryProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [records, setRecords] = useState<AnalysisRecord[]>([]);
  const [persistenceMode, setPersistenceMode] = useState<HistoryPersistenceMode>("loading");
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    let cancelled = false;

    fetch("/api/history?limit=50", { cache: "no-store" })
      .then(async (res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data) => {
        if (!cancelled && data && Array.isArray(data.records)) {
          setRecords(data.records);
          setPersistenceMode("mongodb");
        }
      })
      .catch(() => {
        if (!cancelled) {
          setPersistenceMode("local_fallback");
          try {
            const saved = localStorage.getItem("qv-analysis-history");
            if (saved) {
              setRecords(JSON.parse(saved));
            }
          } catch {
            // Ignore corrupted local storage
          }
        }
      });

    setMounted(true);
    return () => {
      cancelled = true;
    };
  }, []);

  const addRecord = (result: AnalysisResult) => {
    const record: AnalysisRecord = {
      id: result.analysis_id,
      timestamp: result.timestamp,
      fileName: result.media_metadata.filename,
      fileSizeBytes: result.media_metadata.file_size_bytes,
      mediaType: result.media_metadata.media_type,
      dimensions: result.media_metadata.dimensions,
      targetDim: result.compression.target_dim,
      projectionApplied: result.classical_vision.projection_applied,
      classificationLabel: result.scientific_evaluation.classification_label,
      mahalanobisDistance: result.scientific_evaluation.reference_distance_mahalanobis,
      anomalyScore: result.scientific_evaluation.anomaly_score_normalized,
      quantumExecutionMs: result.quantum_analytics.execution_time_ms,
      totalMs: result.execution_timings.total_ms,
      fullResult: result,
    };

    setRecords((prev) => {
      const updated = [record, ...prev.filter((r) => r.id !== record.id)].slice(0, 50);
      try {
        localStorage.setItem("qv-analysis-history", JSON.stringify(updated));
      } catch (e) {
        // storage overflow guard
      }
      return updated;
    });
  };

  const clearHistory = () => {
    setRecords([]);
    try {
      localStorage.removeItem("qv-analysis-history");
    } catch (e) {}
  };

  const removeRecord = (id: string) => {
    setRecords((prev) => {
      const updated = prev.filter((r) => r.id !== id);
      try {
        localStorage.setItem("qv-analysis-history", JSON.stringify(updated));
      } catch (e) {}
      return updated;
    });
    fetch(`/api/history/${encodeURIComponent(id)}`, { method: "DELETE" }).catch(() => {});
  };

  return (
    <HistoryContext.Provider value={{ records, persistenceMode, addRecord, clearHistory, removeRecord }}>
      {children}
    </HistoryContext.Provider>
  );
};

export const useHistory = (): HistoryContextType => {
  const ctx = useContext(HistoryContext);
  if (!ctx) {
    throw new Error("useHistory must be used within a HistoryProvider");
  }
  return ctx;
};
