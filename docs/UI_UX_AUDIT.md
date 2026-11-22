# PROJECT Q-VERITAS — COMPREHENSIVE UI/UX & FRONTEND AUDIT

**Document Identifier:** QV-AUDIT-UIUX-001  
**Evaluation Target:** Next.js 14 Research Frontend (`frontend/`)  
**Auditor Roles:** Senior Product Designer, UX Architect, Frontend Design Engineer  
**Date:** 2026-11-08  
**Status:** COMPLETE (Design Specification Phase — No Code Modified)  

---

## 1. Executive Summary

Project Q-Veritas is a scientific research platform for hybrid classical-quantum media forensics, evaluating whether Hilbert space embeddings and Variational Quantum Circuits (VQC) can expose synthetic and manipulated media anomalies.

The current frontend was built as an initial functional proof-of-concept. While it successfully establishes an end-to-end connection to the FastAPI backend through a secure Backend-For-Frontend (BFF) proxy, its user interface suffers from significant structural, aesthetic, and architectural shortcomings:

1. **Aesthetic Misalignment:** The UI leans toward a generic "dark cyber AI" look (oversized glowing hero, gradient badges, pure black backgrounds, neon sky-blue accents) rather than the restrained, credible aesthetic of high-end scientific laboratory tools (e.g., Linear, Stripe Dashboard, Notion, or analytical desktop instrumentation).
2. **Severely Constrained Architecture:** Only **2 pages** exist (`/` and `/analyze`). The Overview page acts as a static promotional landing page rather than an operational dashboard, while `/analyze` bundles image and video inspection into an inflexible single-column form without timeline scrubbing or temporal analytics.
3. **Unused Dependencies & Hand-Crafted Fragility:** The repository includes `@radix-ui/react-tabs`, `@radix-ui/react-dialog`, `@radix-ui/react-dropdown-menu`, and `@radix-ui/react-tooltip` in `package.json`, but none are utilized. Complex states (tooltips, modals, accessible tab navigation) are completely absent.
4. **Zero Light Mode Support:** The codebase hardcodes `class="dark"` and uses unmapped hex colors (`#0B0F17`, `#111827`, `#1F2937`) directly in TSX files, causing total failure if light mode is invoked.
5. **Accessibility & Usability Failures:** Several text elements fail WCAG 2.1 AA contrast requirements (< 4.5:1), keyboard focus indicators are absent, and screen reader announcements for asynchronous execution states are missing.

---

## 2. Page-by-Page & Component Inspection

### 2.1 Root Layout & Global Shell (`frontend/app/layout.tsx` & `globals.css`)
- **Inspection Findings:**
  - `RootLayout` forces `className="dark"` on `<html>`, permanently disabling user system preferences or theme toggling.
  - Background is hardcoded to `#0B0F17` (a deep saturated navy-black) with raw text in `text-slate-100`.
  - Spacing is globally locked to `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8`, which is appropriate for landing pages but overly restrictive for multi-panel data analysis dashboards requiring high information density.
  - The footer includes hardcoded institutional references ("Stanford / MIT / Harvard Academic Evaluation Baseline") that represent aspirational research benchmarks rather than authentic affiliations, degrading academic credibility.
- **Defects:**
  - Inflexible container constraints prevent full-width data grids.
  - No CSS theme tokens for light mode.
  - No toast notifications or persistent job drawer container.

### 2.2 Top Navigation Header (`frontend/components/layout/Navbar.tsx`)
- **Inspection Findings:**
  - Fixed horizontal navbar (`h-16`) with sticky blur (`backdrop-blur bg-[#0B0F17]/90`).
  - Contains an animated pulsing status badge (`SIMULATOR: ONLINE (CPU)`) polling `/api/health` every 30 seconds.
  - Brand mark uses an oversized gradient box (`bg-gradient-to-br from-sky-500 to-indigo-600 shadow-lg shadow-sky-500/20`) with an `Atom` icon.
  - Navigation links: Only 2 internal links (`Overview`, `Media Analysis`) and 1 external link to FastAPI docs (`/docs`).
- **Defects:**
  - Navigation fails to provide hierarchy or routing for the platform's actual scientific functions (Video Studio, Comparison Matrix, History, Model Registry, Experiments).
  - Mobile responsiveness is poorly handled: `hidden md:flex` simply hides the navigation on mobile screens without providing an accessible mobile menu drawer or bottom sheet.
  - Polling interval is hardcoded in client state without global state caching (SWR/TanStack Query), triggering unnecessary re-renders.

### 2.3 Overview Page (`frontend/app/page.tsx`)
- **Inspection Findings:**
  - Modeled as a SaaS landing page with a hero banner, 3 architectural cards (ViT-B/16, PCA, VQC), and an academic integrity disclaimer.
  - All content is static marketing-style copy.
- **Defects:**
  - **Zero Live Data:** The overview provides no operational awareness. It does not display recent analysis throughput, model status, dataset statistics, or active system telemetry.
  - **Oversized Typography:** Hero title is `text-3xl sm:text-4xl font-extrabold`, taking up prime vertical screen estate without providing functional value to a researcher.
  - **Dead Ends:** The cards are non-interactive static display blocks that do not link to their respective research specifications or documentation.

### 2.4 Media Analysis Laboratory (`frontend/app/analyze/page.tsx`)
- **Inspection Findings:**
  - Single monolithic component (326 lines) managing file upload, form state, dimension toggling, submission, error handling, and visual rendering.
  - Left column (5 cols) handles ingestion and controls; right column (7 cols) displays results.
  - Provides dimension selection ($d=4$ vs $d=8$) and an explicit 512-dim linear projection toggle ($768 \rightarrow 512$).
- **Defects:**
  - **No Workflow Separation for Video:** Video files (.mp4) share the identical upload box as static images. Uploading a video merely renders an amber warning banner note that only 16 frames are mean-pooled. There is no video player, no timeline scrubber, no frame-level anomaly breakdown, and no inter-frame variance graph.
  - **Transient State / No Session History:** If the user refreshes or selects another image, the previous analysis vanishes completely. There is no history log, local caching, or exportable permalink.
  - **No Zoom or Region-of-Interest (ROI) Inspection:** The image preview is constrained to a tiny thumbnail (`max-h-56`), making it impossible to visually inspect micro-artifacts, compression blocking, or facial boundary seams.
  - **Information Hierarchy in Results:** Results are dumped into three arbitrary metric boxes (`Mahalanobis Distance`, `Anomaly Score`, `Classical RBF Affinity`). Non-expert users cannot decipher whether $15.738$ indicates high risk or baseline normality.
  - **No Report Generation:** Lacks export to PDF, JSON, or CSV for academic reproducibility.

### 2.5 Data Visualizers (`QuantumBarChart.tsx` & `TensorTraceViewer.tsx`)
- **Inspection Findings:**
  - `QuantumBarChart.tsx` uses Recharts `ResponsiveContainer` to plot Pauli-$Z$ expectations in $[-1.0, +1.0]$. Positive bars are colored `#38BDF8` (sky) and negative are `#818CF8` (indigo).
  - `TensorTraceViewer.tsx` displays a vertical 4-step execution waterfall with step timings and tensor shapes.
- **Defects:**
  - Recharts component lacks proper accessibility attributes (`role="img"`, `aria-label`).
  - Tooltip styling uses dark inline styles that do not inherit design tokens.
  - The bar chart lacks uncertainty bounds, error bars, or baseline reference overlays (e.g. expected distribution for authentic media).
  - `TensorTraceViewer` is static text; clicking a tensor step does not reveal raw vector data or dimensional parameters.

---

## 3. Aesthetic & Styling Evaluation

| Attribute | Existing Implementation | Scientific Software Best Practice | Evaluation |
| :--- | :--- | :--- | :--- |
| **Color Base** | Pitch-black `#0B0F17` & dark navy `#111827` | Warm off-white (Light) / Muted Charcoal (Dark) | **Fails:** High eye-strain; feels like a gaming dashboard. |
| **Accent Hue** | Electric neon sky blue (`#38bdf8`) | Restrained scientific cobalt (`#2563EB` / `#3B82F6`) | **Needs Refinement:** Too bright for continuous lab usage. |
| **Gradients** | Multi-color blue-to-indigo gradient badges | Solid, subtle single-hue borders and muted tint fills | **Fails:** Visual clutter; generic AI template look. |
| **Card Borders** | High-contrast `#1F2937` borders | Hairline 1px borders with subtle opacity (`rgba(255,255,255,0.08)`) | **Mediocre:** Rigid and visually heavy. |
| **Typography Scale** | Erratic font sizes (`text-[10px]`, `text-[11px]`, `text-4xl`) | Strict 8-step modular scale (11px, 12px, 13px, 14px, 16px, 20px, 24px, 32px) | **Fails:** Inconsistent hierarchy. |
| **Font Pairing** | Inter + JetBrains Mono (partially unconfigured) | Inter / SF Pro for UI; JetBrains Mono for telemetry & vectors | **Needs Standardization:** Monospace used excessively for normal labels. |
| **Iconography** | Inconsistent Lucide icon sizes (14px, 16px, 20px, 24px, 48px) | Standardized 16px / 20px icon grid with optical alignment | **Needs Refinement:** Icon scaling lacks systematic sizing. |
| **Shadows** | Neon glow shadows (`shadow-sky-500/20`) | Neutral ambient diffuse elevation shadows | **Fails:** Artificial neon glow aesthetic. |

---

## 4. Accessibility (WCAG 2.1 AA) & Usability Evaluation

### 4.1 Color Contrast Failures
- `text-slate-500` (`#64748B`) rendered against `#0B0F17` yields a contrast ratio of **3.62:1**. WCAG AA requires a minimum of **4.5:1** for normal text.
- Secondary labels in the tensor waterfall (`text-slate-400` on `#0B0F17`) sit on the borderline of legibility under varying ambient lighting conditions.

### 4.2 Keyboard Navigation & Focus Indicators
- Custom toggle buttons (`d=4`, `d=8`, and `apply512`) lack `:focus-visible` styling. Users navigating via Tab key cannot determine current keyboard focus.
- The drag-and-drop file upload target is a non-semantic `<div>` with an `onClick` listener. It is not reachable via standard Tab navigation without activating the hidden `<input>`.

### 4.3 Screen Reader (ARIA) Deficiencies
- The upload zone lacks `aria-describedby` explaining accepted file formats and size constraints.
- Loading states rely purely on an animated spinning icon (`<Atom className="animate-spin" />`) without an `aria-live="polite"` region to inform screen readers of pipeline execution.
- Charts do not provide an accessible table alternative or summary data table.

---

## 5. Information Architecture & Navigation Audit

### Current Structure:
```
/ (Overview Landing)
/analyze (Combined Image & Video Form)
```

### Deficiencies in Current IA:
1. **No Distinction Between Media Modalities:** Image forensics and video forensics require vastly different workflows. Images require spatial heatmaps and patch inspection; videos require frame timelines, temporal delta curves, and clip segmentation. Combining both into one page severely compromises usability.
2. **Missing Research Discovery Tools:** A forensic scientist cannot view previous analyses, compare classical models against quantum circuits, inspect the calibration dataset, or review ViT-B/16 checkpoint parameters.
3. **No Workspace / Session Concept:** Every analysis is a one-off hit. In real forensics, media files belong to cases or research batches.

---

## 6. Features That Already Work & MUST BE PRESERVED

During the redesign, the following core engineering functionality must be strictly preserved without regression:

1. **Backend-For-Frontend (BFF) Security Isolation:**
   - `frontend/app/api/analyze/route.ts` isolates the backend API key (`qv-academic-research-key-2026`). The browser never carries privileged secrets.
   - 20 MB payload limit guard and `AbortSignal.timeout(35000)`.
   - Client IP forwarding via `X-Forwarded-For`.
2. **Backend Health Check Integration:**
   - Polling `/api/health` and surfacing device capabilities (e.g. CPU/CUDA, PennyLane simulator state).
3. **Real Scientific Data Contracts:**
   - All TypeScript interfaces in `frontend/types/analysis.ts` (`AnalysisResult`, `ClassicalVisionMetrics`, `CompressionMetrics`, `QuantumAnalytics`, `ScientificEvaluation`).
4. **ViT-B/16 & PCA Model Selectors:**
   - Clean support for target quantum dimensions $d=4$ and $d=8$, and PRD 512 projection toggle.
5. **Exact Scientific Calculation Outputs:**
   - Continuous Pauli-$Z$ observable spectrum $\langle Z_i \rangle \in [-1, +1]$.
   - Mahalanobis distance in calibrated PCA latent space.
   - Normalized anomaly scores and academic disclaimer text.
