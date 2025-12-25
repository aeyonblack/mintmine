<script setup lang="ts">
// Enhanced background art with gradient orbs, flowing lines, and geometric patterns
</script>

<template>
  <div class="fixed inset-0 z-0 overflow-hidden pointer-events-none" aria-hidden="true">
    <!-- Base Gradient -->
    <div
      class="absolute inset-0 bg-gradient-to-b from-strata-950 via-strata-950 to-strata-900"
    ></div>

    <!-- Large Gradient Orbs -->
    <div
      class="absolute -top-[300px] -left-[200px] w-[600px] h-[600px] rounded-full animate-blob"
      style="
        background: radial-gradient(circle, rgba(0, 220, 130, 0.15) 0%, transparent 70%);
        filter: blur(60px);
      "
    ></div>
    <div
      class="absolute top-[30%] -right-[150px] w-[500px] h-[500px] rounded-full animate-blob"
      style="
        background: radial-gradient(circle, rgba(99, 102, 241, 0.12) 0%, transparent 70%);
        filter: blur(80px);
        animation-delay: 2s;
      "
    ></div>
    <div
      class="absolute -bottom-[200px] left-[20%] w-[700px] h-[700px] rounded-full animate-blob"
      style="
        background: radial-gradient(circle, rgba(0, 220, 130, 0.1) 0%, transparent 60%);
        filter: blur(100px);
        animation-delay: 4s;
      "
    ></div>

    <!-- Accent Glow Spot -->
    <div
      class="absolute top-[60%] right-[10%] w-[300px] h-[300px] rounded-full"
      style="
        background: radial-gradient(circle, rgba(244, 63, 94, 0.08) 0%, transparent 70%);
        filter: blur(60px);
      "
    ></div>

    <!-- Flowing Topographic Lines -->
    <svg
      class="absolute inset-0 w-full h-full"
      xmlns="http://www.w3.org/2000/svg"
      preserveAspectRatio="xMidYMid slice"
    >
      <defs>
        <linearGradient id="line-gradient" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#00DC82" stop-opacity="0.1" />
          <stop offset="50%" stop-color="#6366f1" stop-opacity="0.05" />
          <stop offset="100%" stop-color="#00DC82" stop-opacity="0.1" />
        </linearGradient>
      </defs>
      <g class="opacity-30">
        <path
          d="M0,200 Q200,150 400,200 T800,200 T1200,200 T1600,200 T2000,200"
          fill="none"
          stroke="url(#line-gradient)"
          stroke-width="1"
        />
        <path
          d="M0,250 Q200,200 400,250 T800,250 T1200,250 T1600,250 T2000,250"
          fill="none"
          stroke="url(#line-gradient)"
          stroke-width="0.8"
        />
        <path
          d="M0,300 Q200,250 400,300 T800,300 T1200,300 T1600,300 T2000,300"
          fill="none"
          stroke="url(#line-gradient)"
          stroke-width="0.6"
        />
        <path
          d="M0,400 Q250,350 500,400 T1000,400 T1500,400 T2000,400"
          fill="none"
          stroke="url(#line-gradient)"
          stroke-width="0.5"
        />
        <path
          d="M0,500 Q300,450 600,500 T1200,500 T1800,500"
          fill="none"
          stroke="url(#line-gradient)"
          stroke-width="0.4"
        />
      </g>
    </svg>

    <!-- Geometric Mesh Sphere (Bottom Right) -->
    <div class="absolute bottom-[-100px] right-[-100px] w-[500px] h-[500px] opacity-60">
      <svg viewBox="0 0 400 400" fill="none" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="mesh-gradient" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#00DC82" />
            <stop offset="40%" stop-color="#6366f1" />
            <stop offset="70%" stop-color="#f43f5e" />
            <stop offset="100%" stop-color="#FBBF24" />
          </linearGradient>
        </defs>
        <!-- Concentric circles -->
        <circle cx="200" cy="200" r="60" stroke="url(#mesh-gradient)" stroke-width="0.5" opacity="0.4" />
        <circle cx="200" cy="200" r="90" stroke="url(#mesh-gradient)" stroke-width="0.5" opacity="0.35" />
        <circle cx="200" cy="200" r="120" stroke="url(#mesh-gradient)" stroke-width="0.5" opacity="0.3" />
        <circle cx="200" cy="200" r="150" stroke="url(#mesh-gradient)" stroke-width="0.5" opacity="0.25" />
        <circle cx="200" cy="200" r="180" stroke="url(#mesh-gradient)" stroke-width="0.5" opacity="0.2" />
        <!-- Radiating lines -->
        <line x1="200" y1="20" x2="200" y2="380" stroke="url(#mesh-gradient)" stroke-width="0.3" opacity="0.2" />
        <line x1="20" y1="200" x2="380" y2="200" stroke="url(#mesh-gradient)" stroke-width="0.3" opacity="0.2" />
        <line x1="50" y1="50" x2="350" y2="350" stroke="url(#mesh-gradient)" stroke-width="0.3" opacity="0.15" />
        <line x1="350" y1="50" x2="50" y2="350" stroke="url(#mesh-gradient)" stroke-width="0.3" opacity="0.15" />
        <!-- Arc segments for 3D effect -->
        <path d="M200,80 Q280,120 280,200" stroke="url(#mesh-gradient)" stroke-width="0.5" fill="none" opacity="0.3" />
        <path d="M200,80 Q120,120 120,200" stroke="url(#mesh-gradient)" stroke-width="0.5" fill="none" opacity="0.3" />
        <path d="M200,320 Q280,280 280,200" stroke="url(#mesh-gradient)" stroke-width="0.5" fill="none" opacity="0.3" />
        <path d="M200,320 Q120,280 120,200" stroke="url(#mesh-gradient)" stroke-width="0.5" fill="none" opacity="0.3" />
      </svg>
    </div>

    <!-- Top Left Accent Geometry -->
    <div class="absolute -top-[50px] -left-[50px] w-[300px] h-[300px] opacity-40">
      <svg viewBox="0 0 300 300" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="0" cy="0" r="50" stroke="#00DC82" stroke-width="0.5" opacity="0.5" />
        <circle cx="0" cy="0" r="100" stroke="#00DC82" stroke-width="0.4" opacity="0.4" />
        <circle cx="0" cy="0" r="150" stroke="#00DC82" stroke-width="0.3" opacity="0.3" />
        <circle cx="0" cy="0" r="200" stroke="#00DC82" stroke-width="0.2" opacity="0.2" />
      </svg>
    </div>

    <!-- Subtle Grid Pattern -->
    <svg class="absolute inset-0 w-full h-full opacity-[0.02]" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="grid" width="60" height="60" patternUnits="userSpaceOnUse">
          <path d="M 60 0 L 0 0 0 60" fill="none" stroke="#94a3b8" stroke-width="0.5" />
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill="url(#grid)" />
    </svg>

    <!-- Dot Pattern Accent -->
    <svg class="absolute inset-0 w-full h-full opacity-[0.03]" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="dots" width="30" height="30" patternUnits="userSpaceOnUse">
          <circle cx="15" cy="15" r="1" fill="#00DC82" />
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill="url(#dots)" />
    </svg>

    <!-- Vignette Overlay -->
    <div
      class="absolute inset-0"
      style="background: radial-gradient(ellipse at center, transparent 0%, rgba(2, 6, 23, 0.4) 100%);"
    ></div>

    <!-- Noise Texture -->
    <div class="absolute inset-0 opacity-[0.02] mix-blend-overlay">
      <svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
        <filter id="noise-filter">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="4" stitchTiles="stitch" />
        </filter>
        <rect width="100%" height="100%" filter="url(#noise-filter)" />
      </svg>
    </div>
  </div>
</template>
