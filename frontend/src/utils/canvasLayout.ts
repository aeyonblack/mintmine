export const DESKTOP_CANVAS_SPLIT_BREAKPOINT = 1280
export const DEFAULT_CANVAS_SPLIT_VW = 50
export const WIDE_CANVAS_START_PX = 1920
export const WIDE_CANVAS_END_PX = 2560
export const WIDE_CANVAS_MIN_FILL_RATIO = 0.7

const clamp = (value: number, min: number, max: number): number => {
  return Math.min(max, Math.max(min, value))
}

type CanvasFillOptions = {
  startPx?: number
  endPx?: number
  minFillRatio?: number
}

/**
 * Returns how much of the right split area the canvas should occupy.
 * - 1.0 means full right-half usage.
 * - Values < 1.0 leave space on the far-right edge on wide monitors.
 */
export function getCanvasSplitFillRatio(
  viewportWidth: number,
  options: CanvasFillOptions = {},
): number {
  const startPx = options.startPx ?? WIDE_CANVAS_START_PX
  const endPx = options.endPx ?? WIDE_CANVAS_END_PX
  const minFillRatio = options.minFillRatio ?? WIDE_CANVAS_MIN_FILL_RATIO

  if (viewportWidth <= startPx) return 1

  const range = Math.max(1, endPx - startPx)
  const progress = clamp((viewportWidth - startPx) / range, 0, 1)

  return 1 - progress * (1 - minFillRatio)
}

export function getCanvasPanelWidthVw(
  splitWidthVw: number,
  viewportWidth: number,
  options: CanvasFillOptions = {},
): number {
  return splitWidthVw * getCanvasSplitFillRatio(viewportWidth, options)
}
