# Q-Veritas — Frontend Route & Component Map

**Document Identifier:** QV-FRONTEND-MAP-001  
**Date:** November 12, 2026

---

## 1. Application Routes (`frontend/app/`)

| Route | Page Title | Backend / BFF Integration |
|---|---|---|
| `/` | Research Control Desk | `/api/health`, `HistoryContext`, `AuthContext` |
| `/analyze` | Image Forensics Workstation | `POST /api/analyze` → `/api/v1/analyze` |
| `/analyze/video` | Temporal Video Forensics Studio | `POST /api/analyze/video` → `/api/v1/analyze/video/temporal` |
| `/history` | Analysis History & Audit Ledger | `GET /api/history`, `DELETE /api/history/[id]` (with `localStorage` fallback) |
| `/quantum` | Quantum Workstation | `/api/health`, `POST /api/experiments/benchmark`, `HistoryContext` |
| `/comparison` | Model Comparison Matrix | `POST /api/experiments/benchmark` |
| `/experiments` | Experiments & Calibration Lab | `POST /api/experiments/evaluate`, `POST /api/experiments/cross-dataset` |
| `/datasets` | Dataset Explorer & Provenance | `GET /api/datasets`, `/api/datasets/benchmarks`, `POST /api/datasets/import`, `POST /api/datasets/synthetic` |
| `/models` | Model Registry & Architecture | On-disk artifact specifications (`ViT-B/16`, `PCA`, `Head v1.0.0`, `PennyLane VQC`, `BiGRU v1`) |
| `/report/[id]` | Forensic Research Report | `HistoryContext` + `GET /api/history/[id]` |
| `/settings` | Settings & Researcher Profile | `/api/auth/{login,register,me}`, `/api/health`, `ThemeContext` |

---

## 2. Shared Design System Components (`frontend/components/`)

- **Layout:** `AppShell.tsx`, `Sidebar.tsx`, `TopHeader.tsx`, `TelemetryFooter.tsx`
- **Auth:** `components/auth/AuthModal.tsx`
- **UI Primitives:** `card.tsx` (7 surface variants), `button.tsx`, `badge.tsx`, `dialog.tsx`, `page-header.tsx`, `metric-card.tsx`, `empty-state.tsx` (`EmptyState`, `LoadingState`, `ErrorState`), `toast.tsx` (`ToastProvider`, `useToast`), `table.tsx`, `tabs.tsx`, `tooltip.tsx`
- **Visualizers & Forensics:** `PipelineFlowVisualizer.tsx`, `QuantumBarChart.tsx`, `TensorTraceViewer.tsx`
