import React from "react";

export const QuantumHeroVisual: React.FC<{ className?: string }> = ({ className = "" }) => {
  return (
    <div className={`relative w-full h-full min-h-[220px] flex items-center justify-center overflow-hidden select-none pointer-events-none ${className}`}>
      {/* Soft Ambient Light Gradient Blobs */}
      <div className="absolute w-52 h-52 rounded-full bg-[#167D8D]/25 dark:bg-[#167D8D]/30 blur-3xl -top-8 -right-8 animate-pulse" />
      <div className="absolute w-44 h-44 rounded-full bg-[#B9E4E8]/20 dark:bg-[#B9E4E8]/15 blur-2xl bottom-0 left-4" />

      {/* Layered Fluid Organic Vector & Orbit Geometry */}
      <svg
        viewBox="0 0 340 240"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="w-full max-w-[340px] h-auto drop-shadow-md"
      >
        <defs>
          <linearGradient id="oceanTealGrad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#167D8D" stopOpacity="0.75" />
            <stop offset="100%" stopColor="#071B2B" stopOpacity="0.9" />
          </linearGradient>
          <linearGradient id="iceAquaGrad" x1="100%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stopColor="#B9E4E8" stopOpacity="0.65" />
            <stop offset="100%" stopColor="#167D8D" stopOpacity="0.25" />
          </linearGradient>
          <radialGradient id="oceanCoreGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#B9E4E8" stopOpacity="0.95" />
            <stop offset="50%" stopColor="#167D8D" stopOpacity="0.5" />
            <stop offset="100%" stopColor="#071B2B" stopOpacity="0" />
          </radialGradient>
        </defs>

        {/* Ambient Orbit 1 (Tilted Ellipse) */}
        <ellipse
          cx="170"
          cy="120"
          rx="135"
          ry="54"
          stroke="currentColor"
          className="text-[#167D8D]/40 dark:text-[#167D8D]/45"
          strokeWidth="1.5"
          strokeDasharray="4 6"
          transform="rotate(-22 170 120)"
        />

        {/* Ambient Orbit 2 (Counter-tilted Ellipse) */}
        <ellipse
          cx="170"
          cy="120"
          rx="128"
          ry="48"
          stroke="currentColor"
          className="text-[#B9E4E8]/50 dark:text-[#B9E4E8]/40"
          strokeWidth="1.5"
          strokeDasharray="6 8"
          transform="rotate(32 170 120)"
        />

        {/* Fluid Organic Wave Layers */}
        <path
          d="M 65 150 Q 120 90, 170 120 T 280 100 Q 300 140, 255 175 T 120 160 Z"
          fill="url(#oceanTealGrad)"
          className="opacity-75 dark:opacity-80"
        />

        <path
          d="M 85 110 Q 140 160, 195 120 T 290 140 Q 255 185, 185 170 T 75 130 Z"
          fill="url(#iceAquaGrad)"
          className="opacity-65 dark:opacity-55"
        />

        {/* Central Quantum State / Manifold Core */}
        <circle cx="170" cy="120" r="32" fill="url(#oceanCoreGlow)" />
        <circle cx="170" cy="120" r="12" className="fill-[#071B2B] stroke-[#B9E4E8]" strokeWidth="2.5" />
        <circle cx="170" cy="120" r="4.5" className="fill-[#B9E4E8]" />

        {/* Satellite Entanglement Nodes & Coordinates */}
        <g className="text-[#167D8D] dark:text-[#B9E4E8]">
          <circle cx="85" cy="85" r="5" className="fill-[#167D8D]" />
          <circle cx="85" cy="85" r="9" stroke="currentColor" strokeWidth="1" opacity="0.7" />
          <line x1="85" y1="85" x2="160" y2="115" stroke="currentColor" strokeWidth="1" strokeDasharray="3 3" opacity="0.6" />

          <circle cx="260" cy="75" r="4.5" className="fill-[#B9E4E8]" />
          <line x1="260" y1="75" x2="180" y2="115" stroke="currentColor" strokeWidth="1" strokeDasharray="3 3" opacity="0.6" />

          <circle cx="245" cy="165" r="4" className="fill-[#167D8D]" />
          <line x1="245" y1="165" x2="178" y2="128" stroke="currentColor" strokeWidth="1" strokeDasharray="3 3" opacity="0.5" />

          <circle cx="105" cy="160" r="4" className="fill-[#B9E4E8]" />
        </g>

        {/* Quantum Notation Badges */}
        <text x="58" y="76" className="fill-[#071B2B] dark:fill-[#B9E4E8] text-[10px] font-mono font-bold">|ψ⟩ d=4</text>
        <text x="265" y="68" className="fill-[#167D8D] dark:fill-[#B9E4E8] text-[10px] font-mono font-bold">⟨Z_i⟩</text>
        <text x="152" y="210" className="fill-[#167D8D] dark:fill-[#B9E4E8]/80 text-[9.5px] font-mono">Aer Sim ψ(t)</text>
      </svg>
    </div>
  );
};
