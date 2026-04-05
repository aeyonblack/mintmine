import RBush from 'rbush'
import knn from 'rbush-knn'

import { LineCollection, PointCollection } from './collections.js'
import { LAYER_LEVELS } from './utils.js'

export default function createPointerEventsHandler(sceneLayerManager, options = {}) {
  const spatialIndex = new RBush()
  let moved = false
  let isPaused = false
  let maxCameraDistance = 8000

  const scene = sceneLayerManager.getScene()

  scene.on('click', handleClick)
  scene.on('mousemove', handleMove)
  scene.on('transform', handleTransform)

  const highlightedNodes = new PointCollection(scene.getGL())
  let primaryWidth = getPrimaryLineWidth(scene.getDrawContext().view.position[2])
  const firstLevelLinks = new LineCollection(scene.getGL(), { width: primaryWidth })
  const secondLevelLinks = new LineCollection(scene.getGL(), { width: primaryWidth / 2 })

  sceneLayerManager.addToLayer(secondLevelLinks, LAYER_LEVELS.edges)
  sceneLayerManager.addToLayer(firstLevelLinks, LAYER_LEVELS.highlightedEdges)
  sceneLayerManager.addToLayer(highlightedNodes, LAYER_LEVELS.nodes)

  if (options.elementsGroupName) {
    sceneLayerManager.addToNamedGroup(firstLevelLinks, options.elementsGroupName)
    sceneLayerManager.addToNamedGroup(secondLevelLinks, options.elementsGroupName)
    sceneLayerManager.addToNamedGroup(highlightedNodes, options.elementsGroupName)
  }

  return {
    addNode,
    clearHighlights,
    focusUI,
    dispose,
    reset,
    setPaused,
    getIndex() {
      return spatialIndex
    },
    setViewBox,
  }

  function setViewBox(newBox) {
    maxCameraDistance = Math.max(newBox.width || 0, newBox.height || 0)
  }

  function handleTransform(e) {
    if (isPaused) return

    const cameraZPosition = e.drawContext.view.position[2]
    firstLevelLinks.width = getPrimaryLineWidth(cameraZPosition)
    secondLevelLinks.width = firstLevelLinks.width / 2
    moved = true
    options.onTransform?.()
  }

  function getPrimaryLineWidth(cameraZPosition) {
    const k = cameraZPosition / maxCameraDistance
    let pixelWidth = 6 - 2 * k
    if (k < 0) pixelWidth = 5
    if (k > 2) pixelWidth = Math.log(k) / Math.log(2) + 1
    return getSceneWidthForPixelWidth(pixelWidth / 8)
  }

  function getSceneWidthForPixelWidth(pixelWidth) {
    const dc = scene.getDrawContext()
    const top = scene.getSceneCoordinate(dc.width / 2, dc.height / 2 - pixelWidth / 2)
    const bottom = scene.getSceneCoordinate(dc.width / 2, dc.height / 2 + pixelWidth / 2)
    return Math.abs(top[1] - bottom[1])
  }

  function reset() {
    spatialIndex.clear()
    clearHighlights()
  }

  function clearHighlights() {
    firstLevelLinks.clear()
    secondLevelLinks.clear()
    highlightedNodes.clear()
  }

  function focusUI(ui) {
    if (!ui) {
      if (moved) {
        moved = false
        return
      }

      clearHighlights()
      options.onFocus?.(null)
      scene.renderFrame()
      return
    }

    moved = false
    clearHighlights()

    options.getHighlightedLinks?.(ui).forEach((linkUI) => {
      const links = linkUI.isFirstLevel ? firstLevelLinks : secondLevelLinks
      links.add(linkUI)
    })

    options.getHighlightedNodes?.(ui).forEach((nodeUI) => highlightedNodes.add(nodeUI))
    options.onFocus?.(ui)
    scene.renderFrame()
  }

  function addNode(ui) {
    const position = ui.position
    const radius = ui.size / 2

    spatialIndex.insert({
      minX: position[0] - radius,
      minY: position[1] - radius,
      maxX: position[0] + radius,
      maxY: position[1] + radius,
      ui,
    })
  }

  function dispose() {
    if (firstLevelLinks.parent) firstLevelLinks.parent.removeChild(firstLevelLinks)
    if (secondLevelLinks.parent) secondLevelLinks.parent.removeChild(secondLevelLinks)
    if (highlightedNodes.parent) highlightedNodes.parent.removeChild(highlightedNodes)

    scene.off('click', handleClick)
    scene.off('mousemove', handleMove)
    scene.off('transform', handleTransform)
  }

  function handleClick(e) {
    const ui = findNearest(e.x, e.y)
    focusUI(ui)
  }

  function setPaused(nextPaused) {
    isPaused = nextPaused
  }

  function handleMove(e) {
    if (isPaused) return

    const ui = findNearest(e.x, e.y)
    if (ui) {
      options.onHover?.({
        clientX: e.originalEvent?.clientX ?? 0,
        clientY: e.originalEvent?.clientY ?? 0,
        data: ui.name,
      })
      return
    }

    options.onHover?.(null)
  }

  function findNearest(x, y) {
    const neighborIds = knn(spatialIndex, x, y, 1)
    const neighbor = neighborIds[0]
    if (!neighbor) return undefined

    const ui = neighbor.ui
    const [uiX, uiY] = ui.position
    const dist = Math.hypot(x - uiX, y - uiY)

    if (dist < ui.size / 2) return ui
    return undefined
  }
}
