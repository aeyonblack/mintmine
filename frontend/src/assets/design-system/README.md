# Mintmine Design System

Dark-first semantic design tokens for consistent, maintainable styling inspired by Maybe's design system.

## Philosophy

Use **semantic tokens** instead of direct color values to enable easy theme experimentation without touching component code. Future theme changes only require updating `tokens.css`.

## Quick Reference

### Text Hierarchy

| Class | Color | Usage |
|-------|-------|-------|
| `text-primary` | White (#ffffff) | Headings, primary content |
| `text-secondary` | Slate-300 (#cbd5e1) | Body text, descriptions |
| `text-tertiary` | Slate-400 (#94a3b8) | Supporting text, labels |
| `text-muted` | Slate-500 (#64748b) | Hints, placeholders |
| `text-subtle` | Slate-600 (#475569) | Disabled, very subtle |

### Backgrounds

| Class | Color | Usage |
|-------|-------|-------|
| `bg-base` | Strata-950 (#0a0a0a) | Main app background |
| `bg-surface` | Strata-900 (#121212) | Cards, panels |
| `bg-surface/80` | 80% opacity | Translucent surfaces |
| `bg-surface/60` | 60% opacity | More translucent |
| `bg-elevated` | Strata-800 (#1a1a1a) | Elevated surfaces |
| `bg-interactive` | Strata-700 (#2a2a2a) | Hover states |

### Brand Colors

| Class | Usage |
|-------|-------|
| `bg-brand` | Primary CTAs |
| `bg-brand-bright` | Hover CTAs |
| `bg-brand-muted` | Brand highlights (10% opacity) |
| `bg-brand-subtle` | Subtle brand (5% opacity) |
| `text-brand` | Links, brand emphasis |
| `text-brand-bright` | Hover links |
| `border-brand` | Brand borders |
| `border-brand-muted` | Muted brand borders (30% opacity) |

### Semantic Colors

Each semantic color has text, background, and border variants:

| Semantic | Text | Background | Background Muted | Border |
|----------|------|------------|------------------|--------|
| Error | `text-error` | `bg-error` | `bg-error-muted` | `border-error` |
| Warning | `text-warning` | `bg-warning` | `bg-warning-muted` | `border-warning` |
| Success | `text-success` | `bg-success` | `bg-success-muted` | `border-success` |
| Info | `text-info` | `bg-info` | `bg-info-muted` | `border-info` |
| Premium | `text-premium` | `bg-premium` | `bg-premium-muted` | `border-premium` |
| Price | `text-price` | `bg-price` | `bg-price-muted` | `border-price` |

**Muted backgrounds** use 10% opacity - perfect for highlights and alerts.
**Info shades** are also available as `bg-info-light`, `bg-info-dark`, and `bg-info-50` through `bg-info-900`.

### Borders

| Class | Usage |
|-------|-------|
| `border-base` | Default borders |
| `border-subtle` | Subtle dividers (50% opacity) |
| `border-muted` | Muted borders |
| `border-interactive` | Hover state borders |

## Component Utilities

Pre-built patterns for common components:

### Buttons

```vue
<!-- Primary CTA -->
<button class="button-primary">Get Started</button>

<!-- Secondary action -->
<button class="button-secondary">Learn More</button>

<!-- Transparent hover -->
<button class="button-ghost">Cancel</button>

<!-- Destructive action -->
<button class="button-danger">Delete</button>

<!-- Size variants -->
<button class="button-primary button-sm">Small</button>
<button class="button-primary button-lg">Large</button>
```

### Inputs

```vue
<!-- Standard input -->
<input type="text" class="input-base" placeholder="Enter text" />

<!-- Textarea -->
<textarea class="textarea-base" placeholder="Enter description"></textarea>

<!-- Glass effect (translucent with blur) -->
<input type="email" class="input-glass" placeholder="you@startup.com" />
```

### Cards

```vue
<!-- Static card -->
<div class="card-base">
  <p>Card content</p>
</div>

<!-- Interactive/clickable card -->
<div class="card-interactive">
  <p>Hoverable card</p>
</div>

<!-- Elevated surface -->
<div class="card-elevated">
  <p>Elevated content</p>
</div>
```

### Badges

```vue
<span class="badge-brand">New</span>
<span class="badge-error">Error</span>
<span class="badge-warning">Warning</span>
<span class="badge-success">Success</span>
<span class="badge-info">Info</span>
<span class="badge-premium">Premium</span>
<span class="badge-price">$19/mo</span>
```

### Alerts

```vue
<!-- Info alert -->
<div class="alert-info">
  <InfoIcon />
  <span>This is an informational message</span>
</div>

<!-- Success alert -->
<div class="alert-success">
  <CheckIcon />
  <span>Operation completed successfully</span>
</div>

<!-- Warning alert -->
<div class="alert-warning">
  <AlertIcon />
  <span>Please review this warning</span>
</div>

<!-- Error alert -->
<div class="alert-error">
  <XIcon />
  <span>An error occurred</span>
</div>
```

### Dividers

```vue
<!-- Horizontal divider -->
<div class="divider-horizontal"></div>

<!-- Vertical divider -->
<div class="divider-vertical"></div>
```

## Migration Guide

### Before (Direct Colors)

```vue
<template>
  <div class="bg-strata-900 border border-strata-700">
    <h1 class="text-white">Heading</h1>
    <p class="text-slate-400">Description</p>
    <input
      class="bg-strata-900/60 border border-strata-700 text-white
             placeholder:text-slate-500 px-5 py-4 rounded-xl
             focus:outline-none focus:ring-2 focus:ring-mint/50
             focus:border-mint/50"
    />
    <button
      class="bg-mint hover:bg-mint-glow text-strata-950
             font-bold px-6 py-4 rounded-xl"
    >
      Submit
    </button>
  </div>
</template>
```

### After (Semantic Tokens)

```vue
<template>
  <div class="bg-surface border border-muted">
    <h1 class="text-primary">Heading</h1>
    <p class="text-tertiary">Description</p>
    <input class="input-glass" />
    <button class="button-primary">Submit</button>
  </div>
</template>
```

## Color Palette

### Brand (Mint)
- Primary: `#A3E635` - Bright lime green
- Glow: `#BEF264` - Brighter variant for hover states
- Dim: `#84CC16` - Darker variant

### Surfaces (Strata)
- 950: `#0a0a0a` - Main background (almost black)
- 900: `#121212` - Secondary surface
- 800: `#1a1a1a` - Elevated surface
- 700: `#2a2a2a` - Interactive/borders

### Semantic
- Error (Pain): `#F43F5E` - Rose for errors/bugs
- Warning: `#F59E0B` - Amber for warnings
- Success: `#10B981` - Emerald for success states
- Info: `#3B82F6` - Blue for informational messages
- Premium: `#A855F7` - Purple for premium features
- Price (Gold): `#FBBF24` - Amber for pricing

## Usage Examples

### Landing Page CTA

```vue
<div class="bg-surface/80 backdrop-blur-xl border border-muted rounded-2xl p-8">
  <h2 class="text-primary text-2xl font-bold mb-4">Get Early Access</h2>
  <p class="text-secondary mb-6">Join the waitlist for exclusive benefits</p>
  <input
    type="email"
    class="input-glass w-full mb-4"
    placeholder="you@startup.com"
  />
  <button class="button-primary w-full">
    Sign Up
  </button>
  <p class="text-muted text-sm mt-4">
    Get <span class="text-brand font-semibold">50% off</span> all plans
  </p>
</div>
```

### Feature Card

```vue
<div class="card-interactive p-6 group">
  <div class="badge-brand mb-4">Step 1</div>
  <h3 class="text-primary text-xl font-bold mb-2">Research Ideas</h3>
  <p class="text-tertiary">
    Validate your startup ideas with real customer research
  </p>
  <div class="mt-4 flex items-center gap-2 text-brand">
    <span>Learn more</span>
    <ArrowRight class="group-hover:translate-x-1 transition-transform" />
  </div>
</div>
```

### Pricing Tier

```vue
<div class="bg-surface border-2 border-brand rounded-2xl p-8">
  <div class="flex items-center justify-between mb-4">
    <h3 class="text-primary text-2xl font-bold">Builder</h3>
    <span class="badge-brand">Recommended</span>
  </div>
  <div class="mb-6">
    <span class="text-price text-4xl font-bold">$39</span>
    <span class="text-muted">/month</span>
  </div>
  <button class="button-primary w-full">Start Building</button>
</div>
```

### Error State

```vue
<div class="alert-error">
  <XCircle :size="20" />
  <div>
    <p class="font-semibold">Validation Failed</p>
    <p class="text-sm opacity-90">Please check your input and try again</p>
  </div>
</div>
```

## Notes

- **Browser Support**: `color-mix()` requires Chrome 111+, Firefox 113+, Safari 16.2+ (all modern browsers)
- **Performance**: CSS-only utilities, no JavaScript runtime cost
- **Gradient Text**: `.gradient-text` class remains unchanged - it's a brand visual element
- **Blog Content**: `.blog-content` styles remain unchanged - content-specific styling
- **Data Visualization**: Kanban cluster colors remain functional, not semantic

## Future Theming

To experiment with new themes, only update `/frontend/src/assets/design-system/tokens.css`:

```css
/* Example: Purple theme variant */
@theme {
  --color-mint: #A855F7;  /* Change brand to purple */
  --color-mint-glow: #C084FC;
  --color-mint-dim: #9333EA;
  /* ... rest stays the same */
}
```

All components automatically update without code changes.
