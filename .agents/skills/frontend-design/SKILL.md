---
name: frontend-design
description: Create distinctive, production-grade frontend interfaces with high design quality. Use this skill when the user asks to build web components, pages, artifacts, posters, or applications (examples include websites, landing pages, dashboards, React components, HTML/CSS layouts, or when styling/beautifying any web UI). Generates creative, polished code and UI design that avoids generic AI aesthetics.
license: Complete terms in LICENSE.txt
---

This skill guides creation of distinctive, production-grade frontend interfaces that avoid generic "AI slop" aesthetics. Implement real working code with exceptional attention to aesthetic details and creative choices.

The user provides frontend requirements: a component, page, application, or interface to build. They may include context about the purpose, audience, or technical constraints.

## MintMine Default System

When working inside MintMine, do not invent a fresh visual system for authenticated product surfaces. Use the existing MintMine design system and extend it consistently.

Use these files as the visual source of truth:
- `frontend/src/assets/design-system/tokens.css`
- `frontend/src/assets/design-system/component-utils.css`
- `frontend/src/assets/main.css`
- `frontend/src/components/billing/PaywallExperience.vue`
- `frontend/src/components/billing/PaywallReviewExperience.vue`
- `frontend/src/layouts/AppLayout.vue`
- `frontend/src/components/ui/ToastContainer.vue`

For MintMine authenticated-product work, default to these rules:
- **Palette**: warm charcoal surfaces, soft ivory primary text, muted stone secondary text, a restrained info-blue for selection/active states, and white/ivory CTA buttons.
- **Primary actions**: use the white CTA treatment from the billing flow. Mint is a secondary accent, not the default button color.
- **Surfaces**: prefer flatter layers with a clear hierarchy. Use restrained borders, soft elevation, and avoid deep nesting.
- **Utilities first**: prefer semantic utilities like `bg-base`, `bg-surface`, `bg-container`, `bg-elevated`, `text-primary`, `text-secondary`, `border-secondary`, and shared button/input/card utilities over one-off colors.
- **No gradients by default**: especially in the authenticated product. Only introduce them if the user explicitly asks for them.
- **Selection states**: use the softer info-blue family for selected tabs, toggles, active pills, and highlighted choices.
- **Charts**: apply the MintMine palette to chart chrome, tooltips, legends, axes, and empty/loading states. Keep data-series colors semantic.
- **Billing and upgrade flows**: the billing/paywall surfaces are the strongest visual reference for tone, spacing, CTA treatment, and hierarchy.

Do not apply this override to landing, blog, or marketing pages unless the user explicitly asks for the authenticated-product palette there too.

## Design Thinking

Before coding, understand the context and commit to a BOLD aesthetic direction:
- **Purpose**: What problem does this interface solve? Who uses it?
- **Tone**: Pick an extreme: brutally minimal, maximalist chaos, retro-futuristic, organic/natural, luxury/refined, playful/toy-like, editorial/magazine, brutalist/raw, art deco/geometric, soft/pastel, industrial/utilitarian, etc. There are so many flavors to choose from. Use these for inspiration but design one that is true to the aesthetic direction.
- **Constraints**: Technical requirements (framework, performance, accessibility).
- **Differentiation**: What makes this UNFORGETTABLE? What's the one thing someone will remember?

**CRITICAL**: Choose a clear conceptual direction and execute it with precision. Bold maximalism and refined minimalism both work - the key is intentionality, not intensity.

Then implement working code (HTML/CSS/JS, React, Vue, etc.) that is:
- Production-grade and functional
- Visually striking and memorable
- Cohesive with a clear aesthetic point-of-view
- Meticulously refined in every detail

## Frontend Aesthetics Guidelines

Focus on:
- **Typography**: Choose fonts that are beautiful, unique, and interesting. Avoid generic fonts like Arial and Inter; opt instead for distinctive choices that elevate the frontend's aesthetics; unexpected, characterful font choices. Pair a distinctive display font with a refined body font.
- **Color & Theme**: Commit to a cohesive aesthetic. Use CSS variables and semantic tokens for consistency. Dominant colors with sharp accents outperform timid, evenly-distributed palettes. In MintMine authenticated-product work, extend the established palette rather than replacing it.
- **Motion**: Use animations for effects and micro-interactions. Prioritize CSS-only solutions for HTML. Use Motion library for React when available. Focus on high-impact moments: one well-orchestrated page load with staggered reveals (animation-delay) creates more delight than scattered micro-interactions. Use scroll-triggering and hover states that surprise.
- **Spatial Composition**: Unexpected layouts. Asymmetry. Overlap. Diagonal flow. Grid-breaking elements. Generous negative space OR controlled density.
- **Backgrounds & Visual Details**: Create atmosphere and depth rather than defaulting to flat emptiness. Add contextual effects and textures that match the aesthetic, but stay restrained in product surfaces. In MintMine authenticated-product work, favor clean surfaces, subtle contrast, and token-driven depth over gradients or decorative effects.

NEVER use generic AI-generated aesthetics like overused font families (Inter, Roboto, Arial, system fonts), cliched color schemes (particularly purple gradients on white backgrounds), predictable layouts and component patterns, and cookie-cutter design that lacks context-specific character.

Interpret creatively and make unexpected choices that feel genuinely designed for the context. No design should be the same. Vary between light and dark themes, different fonts, different aesthetics. NEVER converge on common choices (Space Grotesk, for example) across generations.

**IMPORTANT**: Match implementation complexity to the aesthetic vision. Maximalist designs need elaborate code with extensive animations and effects. Minimalist or refined designs need restraint, precision, and careful attention to spacing, typography, and subtle details. Elegance comes from executing the vision well.

Remember: Claude is capable of extraordinary creative work. Don't hold back, show what can truly be created when thinking outside the box and committing fully to a distinctive vision.
