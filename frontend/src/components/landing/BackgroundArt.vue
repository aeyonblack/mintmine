<script setup lang="ts">
// Minimal solid background
</script>

<template>
  <div class="fixed inset-0 z-0 overflow-hidden pointer-events-none" aria-hidden="true">
    <!-- Solid Matte Background -->
    <div class="absolute inset-0 bg-strata-950"></div>

    <!-- Subtle Noise Texture for matte feel -->
    <div class="absolute inset-0 opacity-[0.015] mix-blend-overlay">
      <svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
        <filter id="noise-filter">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="4" stitchTiles="stitch" />
        </filter>
        <rect width="100%" height="100%" filter="url(#noise-filter)" />
      </svg>
    </div>
  </div>
</template>
