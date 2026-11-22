# Q-Veritas — Visual Design System Specification
## Art Direction: Premium Liquid Morphism & Fluid Scientific Workstation

**Document Identifier:** QV-DESIGN-SYS-003  
**Date:** November 12, 2026  
**Application:** Q-Veritas Hybrid Classical-Quantum Media Forensics Platform  

---

## 1. Brand Identity & Product Persona

- **Product Name:** Q-Veritas
- **Descriptor:** Hybrid Classical-Quantum Media Forensics and Authenticity Research Platform
- **Persona:** Intelligent, precise, calm, sophisticated, scientific, modern, and strictly trustworthy.
- **Explicit Anti-Patterns Rejected:**
  - No generic AI SaaS gradients (purple-to-blue neon washes)
  - No crypto/fintech dashboards (unearned upward trend arrows, coin tickers)
  - No gaming/cyberpunk aesthetics (glowing grid lines, HUD crosshairs, neon borders)
  - No overdecorated glassmorphism (blurs behind dense technical tables, low-contrast text)

---

## 2. Official Brand Palette (100% Preserved)

| Token Name | Hex Code | Light Theme Application | Dark Theme Application |
|---|---|---|---|
| **Sage** | `#8FA28A` | Primary interactive accent, focus rings, operational indicators | Primary accent, active tab indicator, active borders |
| **Soft Sage** | `#C7D3C0` | Strong borders, table outlines, subtle badge borders | Secondary text, subtle specular highlights on glass |
| **Warm Ivory** | `#F7F4ED` | Main application canvas backdrop, card highlights | Primary high-contrast typography, icon fills |
| **Muted Gold** | `#C8A96B` | Anomaly indicators, calibration alerts, ochre accents | Quantum expectation highlights, warning badges |
| **Deep Forest** | `#151914` | Primary body and heading typography | Primary application canvas backdrop, dark drawer base |
| **Dark Surface** | `#1F251E` | High-contrast dark badge backgrounds | Elevated workstation panels, card containers |

### Derived Transparent Variants
- `var(--liquid-surface)`: `rgba(255, 255, 255, 0.72)` (light) / `rgba(31, 37, 30, 0.74)` (dark)
- `var(--liquid-nav)`: `rgba(247, 244, 237, 0.78)` (light) / `rgba(21, 25, 20, 0.80)` (dark)
- `var(--liquid-translucent)`: `rgba(247, 244, 237, 0.58)` (light) / `rgba(31, 37, 30, 0.56)` (dark)
- `var(--liquid-border)`: `rgba(143, 162, 138, 0.30)` (light) / `rgba(199, 211, 192, 0.16)` (dark)
- `var(--liquid-highlight)`: `rgba(255, 255, 255, 0.65)` (light) / `rgba(199, 211, 192, 0.10)` (dark)

---

## 3. Surface & Elevation Hierarchy

To preserve absolute scientific readability while achieving a premium liquid visual aesthetic, Q-Veritas uses a strict dual-surface rule:

1. **Selective Liquid Morphism Surfaces:**
   - **Where applied:** Navigation bar (`TopHeader`), fixed sidebar (`Sidebar`), hero sections, floating modal dialogs (`AuthModal`, delete confirmation), and the `QuantumHeroVisual`.
   - **Properties:** `backdrop-filter: blur(14-16px) saturate(140%)`, specular inner highlight line (`inset 0 1px 0 ...`), soft ambient shadow (`0 10px 30px -12px ...`).
2. **Solid Workstation Surfaces:**
   - **Where applied:** Forensic analysis ledgers, dataset split manifests, keyframe timelines, model comparison tables, and configuration forms.
   - **Properties:** Opaque background (`#FFFFFF` in light, `#1F251E` in dark), crisp 1px borders (`#E0DACF` / `#2D382B`), zero background blur beneath text.

---

## 4. Typographic System

- **Primary Sans:** Inter (`var(--font-inter)`), geometric, neutral, optimized for dense scientific labels.
- **Monospaced:** JetBrains Mono (`var(--font-mono)`), used for UUIDs, SHA-256 digests, qubit counts ($d=4, d=8$), execution latencies ($ms$), and mathematical formulas.
- **Accessibility:** Text contrast exceeds WCAG 2.1 AA on all surfaces (Primary text on canvas: 14.25:1 light, 16.19:1 dark).
