import fuzzysort from 'fuzzysort'

export const MAP_COLORS = {
  primaryHighlight: 0x7dc4ffff,
  secondaryHighlight: 0xb5dcffff,
  tertiaryNode: 0xdcdcdcff,
  boundaryFill: 0x14355aa6,
}

export const LAYER_LEVELS = {
  polygons: 0,
  edges: 5,
  highlightedEdges: 7,
  nodes: 10,
  text: 14,
}

export const NAMED_GROUPS = {
  main: 'main-graph-view',
}

export function createFuzzySearcher() {
  let words = []

  return {
    addWord(word) {
      words.push(word)
    },
    clear() {
      words = []
    },
    find(query, limit = 10) {
      const input = query.trim()
      if (!input) return Promise.resolve([])

      const results = fuzzysort.go(input, words, { limit })
      return Promise.resolve(
        results.map((result) => ({
          html: fuzzysort.highlight(
            result,
            '<mark class="rounded-sm bg-info/18 px-0.5 text-primary">',
            '</mark>',
          ),
          text: result.target,
        })),
      )
    },
  }
}

export function getComplimentaryColor(color, lightningFactor = 1.35, alpha = 0xaa) {
  const r = (color >> 24) & 0xff
  const g = (color >> 16) & 0xff
  const b = (color >> 8) & 0xff
  let [h, s, l] = rgbToHsl(r, g, b)
  if (l > 0.5) lightningFactor = 0.8
  const [r0, g0, b0] = hslToRgb(h, s, Math.min(1, l * lightningFactor))
  return (r0 << 24) | (g0 << 16) | (b0 << 8) | alpha
}

export function debounce(cb, ms) {
  let lastCall = Date.now()
  let handle = 0

  return function debounced(...args) {
    const now = Date.now()
    const elapsed = now - lastCall
    window.clearTimeout(handle)

    if (elapsed > ms) {
      lastCall = now
      cb(...args)
      return
    }

    handle = window.setTimeout(() => {
      lastCall = Date.now()
      cb(...args)
    }, ms)
  }
}

export function formatNumber(value) {
  return value.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

export function createTransformParser() {
  let isDirty = false
  let tx = 0
  let ty = 0
  const transformStack = []

  return {
    pushTransform,
    popTransform,
    transform,
  }

  function pushTransform(transformStr) {
    isDirty = true
    transformStack.push(parseTransform(transformStr))
  }

  function popTransform() {
    if (transformStack.length === 0) throw new Error('Nothing to pop')
    transformStack.pop()
    isDirty = true
  }

  function parseTransform(str) {
    const transformNumbers = str.match(/matrix\((.+)\)$/i)
    if (!transformNumbers) {
      throw new Error(`Unknown transformation record: ${str}`)
    }

    const coefficients = transformNumbers[1]
      .split(',')
      .map((x) => Number.parseFloat(x))
      .filter(finiteNumber)

    if (coefficients.length !== 6) {
      throw new Error('Only matrix(a,b,c,d,e,f) is supported at the moment')
    }

    return coefficients
  }

  function transform(x, y) {
    updateTransform()
    return [x + tx, y - ty, 0]
  }

  function updateTransform() {
    if (!isDirty) return

    tx = 0
    ty = 0

    transformStack.forEach((record) => {
      tx += record[4]
      ty += record[5]
    })

    isDirty = false
  }
}

export function finiteNumber(x) {
  return Number.isFinite(x)
}

export function getNumericAttribute(el, name, defaultValue) {
  const value = Number.parseFloat(el.attributes.get(name))
  if (!Number.isFinite(value)) {
    if (defaultValue !== undefined) return defaultValue
    throw new Error(`Element ${el.tagName} does not have a finite numeric attribute ${name}`)
  }

  return value
}

export function getTextAttribute(el, name) {
  return el.attributes.get(name) || ''
}

export function rgbArrayToColor(rgbArray) {
  return (rgbArray[0] << 24) | (rgbArray[1] << 16) | (rgbArray[2] << 8) | 0xff
}

export function copyPosition(pos) {
  return [pos[0], pos[1], pos[2] || 0]
}

export function padBounds(bounds, paddingRatio = 0.18) {
  const width = bounds.right - bounds.left || 1
  const height = bounds.bottom - bounds.top || 1
  const padX = width * paddingRatio
  const padY = height * paddingRatio

  return {
    left: bounds.left - padX,
    top: bounds.top - padY,
    right: bounds.right + padX,
    bottom: bounds.bottom + padY,
  }
}

export function toSceneViewBox(viewBox) {
  return {
    left: viewBox.left,
    top: viewBox.top,
    right: viewBox.left + viewBox.width,
    bottom: viewBox.top + viewBox.height,
  }
}

export function resolveGraphAssetUrl(baseUrl, assetName) {
  const base = new URL(baseUrl)
  base.pathname = `${base.pathname.slice(0, base.pathname.lastIndexOf('/') + 1)}${assetName}`
  return base.toString()
}

function rgbToHsl(r, g, b) {
  r /= 255
  g /= 255
  b /= 255

  const max = Math.max(r, g, b)
  const min = Math.min(r, g, b)
  let h
  let s
  const l = (max + min) / 2

  if (max === min) {
    h = 0
    s = 0
  } else {
    const d = max - min
    s = l > 0.5 ? d / (2 - max - min) : d / (max + min)

    switch (max) {
      case r:
        h = (g - b) / d + (g < b ? 6 : 0)
        break
      case g:
        h = (b - r) / d + 2
        break
      default:
        h = (r - g) / d + 4
        break
    }

    h /= 6
  }

  return [h, s, l]
}

function hslToRgb(h, s, l) {
  let r
  let g
  let b

  if (s === 0) {
    r = l
    g = l
    b = l
  } else {
    const q = l < 0.5 ? l * (1 + s) : l + s - l * s
    const p = 2 * l - q

    r = hue2rgb(p, q, h + 1 / 3)
    g = hue2rgb(p, q, h)
    b = hue2rgb(p, q, h - 1 / 3)
  }

  return [Math.round(r * 255), Math.round(g * 255), Math.round(b * 255)]
}

function hue2rgb(p, q, t) {
  if (t < 0) t += 1
  if (t > 1) t -= 1
  if (t < 1 / 6) return p + (q - p) * 6 * t
  if (t < 1 / 2) return q
  if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6
  return p
}
