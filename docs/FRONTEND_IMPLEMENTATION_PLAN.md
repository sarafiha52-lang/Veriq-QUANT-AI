# PROJECT Q-VERITAS — FRONTEND REDESIGN IMPLEMENTATION PLAN

**Document Identifier:** QV-PLAN-FRONTEND-001  
**Target:** Next.js 14 Research Workspace Redesign  
**Version:** 1.0.0  
**Phase:** Planning & Specification (Awaiting Review Approval)  

---

## 1. Context & Objectives

The goal of this redesign is to evolve the existing 2-page prototype into a **10-screen, research-grade hybrid classical-quantum media forensics platform**. 

### Primary Objectives:
1. **Preserve All Working Integrations:** The existing BFF proxy (`/api/analyze`), health polling (`/api/health`), type contracts, and backend communication must remain 100% functional without breaking changes.
2. **Implement Dual-Theme Scientific System:** Transform the current hardcoded dark-cyber aesthetic into an understated, precise, laboratory desktop application aesthetic (warm off-white in light mode; muted charcoal/slate in dark mode; scientific cobalt accents).
3. **Expand Information Architecture:** Transition from a basic landing page to a persistent multi-panel workbench shell supporting dedicated workspaces for Image Forensics, Video Forensics, History, Reports, and Quantum Benchmarks.
4. **Leverage Existing Radix Primitives:** Cleanly utilize `@radix-ui/react-tabs`, `dialog`, `dropdown-menu`, and `tooltip` to provide accessible, keyboard-navigable components.

---

## 2. Component Architecture & Directory Structure

To maintain modularity and avoid code duplication, the frontend will be structured into distinct atomic layers:

```
frontend/
├── app/
│   ├── layout.tsx                    # Workbench shell with ThemeProvider & persistent hardware bar
│   ├── page.tsx                      # Screen 1: Overview Dashboard (Live telemetry & jobs)
│   ├── analyze/
│   │   ├── page.tsx                  # Redirect or selector
│   │   ├── image/page.tsx            # Screen 2: Image Forensics Laboratory
│   │   └── video/page.tsx            # Screen 3: Video Forensics Studio
│   ├── history/page.tsx              # Screen 4: Analysis History & Audit Ledger
│   ├── report/[id]/page.tsx          # Screen 5: Forensic Report Dossier
│   ├── experiments/page.tsx          # Screen 6: Research Experiments Laboratory
│   ├── comparison/page.tsx           # Screen 7: Classical vs Quantum Comparison
│   ├── datasets/page.tsx             # Screen 8: Dataset Explorer & Corpus Provenance
│   ├── models/page.tsx               # Screen 9: Model Information & Architecture Registry
│   └── settings/page.tsx             # Screen 10: System Status & Settings
│
├── components/
│   ├── layout/
│   │   ├── AppShell.tsx              # Persistent workbench container
│   │   ├── Sidebar.tsx               # Collapsible 10-screen navigation sidebar
│   │   ├── TopHeader.tsx             # Breadcrumbs, quick search, theme toggle
│   │   └── TelemetryFooter.tsx       # Live hardware & simulator status bar
│   │
│   ├── ui/                           # Reusable atomic design system primitives
│   │   ├── button.tsx                # Accessible buttons (primary, outline, ghost)
│   │   ├── badge.tsx                 # Semantic status pills & verdict badges
│   │   ├── card.tsx                  # Subtle 1px bordered containers
│   │   ├── input.tsx                 # Form inputs & search bars
│   │   ├── tabs.tsx                  # Accessible Radix tab strips
│   │   ├── tooltip.tsx               # Physics-based Radix tooltips
│   │   ├── dialog.tsx                # Accessible Radix modal dialogs
│   │   └── table.tsx                 # Dense scientific data tables
│   │
│   ├── forensics/                    # Forensic domain components
│   │   ├── MediaUploader.tsx         # Drag-and-drop ingestion with validation
│   │   ├── ImageZoomViewer.tsx       # Zoom/pan viewport for micro-artifacts
│   │   ├── VideoTimelineScrubber.tsx # Frame reel and temporal drift chart
│   │   ├── MetricCallout.tsx         # Precision numerical display with uncertainty
│   │   └── VerdictBanner.tsx         # Standardized scientific integrity banner
│   │
│   └── visualizers/                  # Specialized scientific data visualizers
│       ├── QuantumBarChart.tsx       # Pauli-Z spectrum (re-themed for dual-mode)
│       ├── TensorTraceWaterfall.tsx  # Enhanced hardware execution waterfall
│       ├── AnomalyRadarChart.tsx     # Classical vs Quantum trade-off radar
│       └── LatentScatterPlot.tsx     # 2D PCA reference corpus distribution
│
├── context/
│   ├── ThemeContext.tsx              # Dual-mode light/dark state provider
│   └── HistoryContext.tsx            # Local session persistence for analyzed jobs
```

---

## 3. Implementation Sequence (Phased Roadmap)

### Phase A: Design Tokens & Layout Shell Foundation
1. **Theme Tokens Setup:** Update `frontend/app/globals.css` with complete `:root` and `.dark` CSS variables.
2. **Tailwind Config Alignment:** Update `frontend/tailwind.config.ts` to map CSS tokens seamlessly to Tailwind classes.
3. **Core UI Primitives:** Create atomic primitives in `components/ui/` (`button.tsx`, `badge.tsx`, `card.tsx`, `tooltip.tsx`, `tabs.tsx`).
4. **Persistent Workbench Shell:** Build `AppShell.tsx`, `Sidebar.tsx`, `TopHeader.tsx`, and `TelemetryFooter.tsx`.
5. **Theme Provider:** Implement `ThemeContext.tsx` supporting Light, Dark, and System modes with zero hydration flash.

### Phase B: Operational Dashboard & Media Analysis Refinement
1. **Screen 1 (Overview Dashboard):** Refactor `frontend/app/page.tsx` from a static landing page into a live telemetry dashboard pulling real data from `/api/health`.
2. **Screen 2 (Image Forensics Lab):** Refactor image ingestion in `frontend/app/analyze/image/page.tsx`. Integrate `ImageZoomViewer.tsx`, preserve the working BFF proxy call to `/api/analyze`, and re-skin `QuantumBarChart.tsx` and `TensorTraceWaterfall.tsx`.
3. **Screen 3 (Video Forensics Studio):** Create `frontend/app/analyze/video/page.tsx` with dedicated HTML5 video scrubber, frame thumbnail grid, and temporal consistency indicators.

### Phase C: Forensics Ledgers, Reports & Experiments
1. **Screen 4 (Analysis History):** Build `frontend/app/history/page.tsx` utilizing local storage ledger to persist previous analyses.
2. **Screen 5 (Forensic Report Dossier):** Build `frontend/app/report/[id]/page.tsx` rendering a publication-grade evidence dossier with JSON export and print styles.
3. **Screen 6 (Experiments Lab):** Build `frontend/app/experiments/page.tsx` for parameter sweep review.
4. **Screen 7 (Classical vs Quantum Comparison):** Build `frontend/app/comparison/page.tsx` with honest tradeoff matrices.

### Phase D: Scientific Provenance, Registry & Settings
1. **Screen 8 (Dataset Explorer):** Build `frontend/app/datasets/page.tsx` displaying the 128 synthetic calibration samples and PCA centroid metrics.
2. **Screen 9 (Model Architecture Registry):** Build `frontend/app/models/page.tsx` documenting ViT-B/16 and VQC circuit parameters.
3. **Screen 10 (System Settings):** Build `frontend/app/settings/page.tsx` with theme switcher, API diagnostics, and cache management.

---

## 4. Exact List of Files to Modify & Create

### Files to Modify:
| File Path | Description of Changes |
| :--- | :--- |
| `frontend/app/globals.css` | Replace hardcoded values with complete dual-theme token variables (`--bg-canvas`, `--text-primary`, etc.). |
| `frontend/tailwind.config.ts` | Map new semantic tokens to Tailwind utility classes. |
| `frontend/app/layout.tsx` | Wrap application in `AppShell` with dual-mode theme support; remove hardcoded dark class and aspirational footer claims. |
| `frontend/app/page.tsx` | Redesign into Screen 1: Operational Mission Control & Hardware Telemetry. |
| `frontend/app/analyze/page.tsx` | Forward to `/analyze/image` or serve as unified media router. |
| `frontend/components/visualizers/QuantumBarChart.tsx` | Re-theme Recharts palette for dual-mode; add accessible data table toggle. |
| `frontend/components/visualizers/TensorTraceViewer.tsx` | Refactor into `TensorTraceWaterfall.tsx` with collapsible step inspector. |

### New Files to Create:
| File Path | Purpose |
| :--- | :--- |
| `frontend/context/ThemeContext.tsx` | Light/Dark theme provider with local storage persistence. |
| `frontend/context/HistoryContext.tsx` | Client-side session storage ledger for analyzed media jobs. |
| `frontend/components/layout/AppShell.tsx` | Persistent multi-panel desktop container. |
| `frontend/components/layout/Sidebar.tsx` | Collapsible 10-screen navigation sidebar. |
| `frontend/components/layout/TopHeader.tsx` | Top breadcrumbs and quick actions bar. |
| `frontend/components/layout/TelemetryFooter.tsx` | Bottom hardware telemetry strip. |
| `frontend/components/ui/button.tsx` | Standardized atomic button. |
| `frontend/components/ui/badge.tsx` | Semantic status and classification badges. |
| `frontend/components/ui/card.tsx` | Precision hairline bordered surface. |
| `frontend/components/ui/tooltip.tsx` | Radix-based scientific tooltips. |
| `frontend/components/ui/tabs.tsx` | Radix-based accessible workbench tabs. |
| `frontend/components/ui/table.tsx` | Data-dense table primitives. |
| `frontend/components/forensics/MediaUploader.tsx` | Standalone accessible media dropzone. |
| `frontend/components/forensics/ImageZoomViewer.tsx` | Zoom/pan pixel viewport. |
| `frontend/components/forensics/VideoTimelineScrubber.tsx`| Video frame reel and temporal consistency plot. |
| `frontend/components/forensics/VerdictBanner.tsx` | Standardized academic disclaimer and verdict. |
| `frontend/app/analyze/image/page.tsx` | Screen 2: Dedicated Image Forensics Laboratory. |
| `frontend/app/analyze/video/page.tsx` | Screen 3: Dedicated Video Forensics Studio. |
| `frontend/app/history/page.tsx` | Screen 4: Analysis History & Audit Ledger. |
| `frontend/app/report/[id]/page.tsx` | Screen 5: Forensic Report Dossier. |
| `frontend/app/experiments/page.tsx` | Screen 6: Research Experiments Laboratory. |
| `frontend/app/comparison/page.tsx` | Screen 7: Classical vs Quantum Comparison. |
| `frontend/app/datasets/page.tsx` | Screen 8: Dataset Explorer & Corpus Provenance. |
| `frontend/app/models/page.tsx` | Screen 9: Model Information & Architecture Registry. |
| `frontend/app/settings/page.tsx` | Screen 10: System Status & Settings. |

---

## 5. Responsive & Accessibility Validation Matrix

| Screen Size | Breakpoint | Target Layout Behavior |
| :--- | :--- | :--- |
| **Desktop Workstation** | $\ge 1280\text{px}$ (`xl`) | Sidebar open (220px), multi-column split views, side-by-side inspect panels. |
| **Laptop** | $1024\text{px} - 1279\text{px}$ (`lg`) | Sidebar collapsible to 56px icon rail; full analytical canvas. |
| **Tablet** | $768\text{px} - 1023\text{px}$ (`md`) | Sidebar in slide-out drawer; single-column stacked panels for complex viewports. |
| **Mobile** | $< 768\text{px}$ (`sm`) | Full-width vertical flow; tables convert to responsive cards; drawer navigation. |

### Accessibility (WCAG 2.1 AA) Compliance Checklist:
- [ ] Minimum contrast ratio of **4.5:1** for all normal text in both Light and Dark themes.
- [ ] Visible, high-contrast `:focus-visible` rings on all interactive elements (`ring-2 ring-blue-500`).
- [ ] Accessible `aria-label` tags on all icon-only buttons.
- [ ] `aria-live="polite"` regions for asynchronous pipeline execution notifications.
- [ ] Alternative HTML data tables provided for all charts and visualizations.
- [ ] Fully keyboard-navigable tab order matching logical visual flow.

---

## 6. Risk Assessment & Mitigations

| Risk | Impact | Mitigation Strategy |
| :--- | :--- | :--- |
| **BFF Proxy Breakage** | Critical | Keep `frontend/app/api/analyze/route.ts` untouched. All new frontend screens will consume `/api/analyze` or `/api/health` without altering payload formats. |
| **Hydration Mismatch in Dark/Light Mode** | Moderate | Implement `suppressHydrationWarning` on `<html>` and use `ThemeContext` mounted checks before rendering client-only elements. |
| **Bundle Size Bloat** | Moderate | Strictly leverage existing dependencies (`recharts`, `@radix-ui/react-*`, `lucide-react`). Do not install heavy external UI frameworks. |
| **Video Decoding Performance** | Low | Video timeline uses frame thumbnails generated by the backend video decoder rather than heavy client-side canvas extraction. |
