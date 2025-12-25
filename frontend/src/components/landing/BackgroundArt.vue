<script setup lang="ts">
// Background art with gradient orbs only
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
