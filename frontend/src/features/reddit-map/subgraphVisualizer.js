import createLayout from 'ngraph.forcelayout'

import { PointCollection } from './collections.js'
import TextCollection from './MSDFTextCollection.js'
import createPointerEventsHandler from './pointerEventsHandler.js'
import { LAYER_LEVELS, MAP_COLORS, copyPosition, getComplimentaryColor, padBounds } from './utils.js'

const EDGE_COLOR = getComplimentaryColor(0x45658dff)

export default function createSubgraphVisualizer(options) {
  const { subgraph, sceneLayerManager, nodeNameToUI, onHover, onFocus, onStatus, onTransform } =
    options

  const scene = sceneLayerManager.getScene()
  const points = new PointCollection(scene.getGL())
  const text = new TextCollection(scene.getGL(), {
    fontPath: '/reddit-map-fonts',
    fontSize: 2,
    opacity: 1,
  })

  const ourNodeNameToUI = new Map()
  let layout
  let raf = 0
  let renderCount = 0
  let prevSize = 0
  let settled = false

  const MAX_FRAMES = 1400
  let moveThreshold = 0.1
  const rootNodeId = getRootNodeId()

  sceneLayerManager.addToLayer(points, LAYER_LEVELS.nodes)
  sceneLayerManager.addToLayer(text, LAYER_LEVELS.text)

  const pointerEvents = createPointerEventsHandler(sceneLayerManager, {
    getGraph: () => (settled ? subgraph : null),
    getHighlightedLinks,
    getHighlightedNodes,
    onHover,
    onFocus,
    onTransform,
  })

  return {
    run,
    dispose,
    focusNode,
    getNameToUI() {
      return ourNodeNameToUI
    },
    hasNode(name) {
      return ourNodeNameToUI.has(name)
    },
    resetView() {
      if (!layout) return
      scene.setViewBox(padBounds(getBoundingRect(), 0.22))
      scene.renderFrame()
      onTransform?.()
    },
    getRootNodeId() {
      return rootNodeId
    },
  }

  function run() {
    sceneLayerManager.hideNamedGroup(options.mainGroupName)
    beginLayout()
  }

  function beginLayout() {
    let minSize = Infinity
    let maxSize = -Infinity

    subgraph.forEachNode((node) => {
      const ui = nodeNameToUI.get(node.id)
      if (!ui) throw new Error(`Missing ui for node: ${node.id}`)

      if (ui.size < minSize) minSize = ui.size
      if (ui.size > maxSize) maxSize = ui.size
    })

    moveThreshold = maxSize * 0.35

    layout = createLayout(subgraph, {
      timeStep: maxSize / 20,
      springLength: maxSize * 3,
      springCoefficient: 1e-4,
      gravity: -maxSize * 100,
      nodeMass(nodeId) {
        return nodeNameToUI.get(nodeId)?.size || 1
      },
    })

    rememberOriginalPositions()
    raf = window.requestAnimationFrame(frame)
  }

  function frame() {
    for (let i = 0; i < 10; i += 1) layout.step()

    const bboxSize = updateNodePositions()
    const movedLength = Math.abs(prevSize - bboxSize)
    prevSize = bboxSize

    const currentBounds = padBounds(getBoundingRect(), 0.22)
    scene.setViewBox(currentBounds)
    scene.renderFrame()
    onTransform?.()

    if (movedLength > moveThreshold && renderCount < MAX_FRAMES) {
      renderCount += 1
      if (renderCount % 12 === 0) {
        onStatus?.({
          phase: 'subgraph',
          message: 'Shaping related communities...',
        })
      }
      raf = window.requestAnimationFrame(frame)
      return
    }

    finishRendering()
  }

  function finishRendering() {
    settled = true

    subgraph.forEachNode((node) => {
      const ui = ourNodeNameToUI.get(node.id)
      pointerEvents.addNode(ui)
      text.addText({
        x: ui.position[0],
        y: ui.position[1] - ui.size * 0.75,
        text: ui.name,
        limit: 2 * ui.size,
        cx: 0.5,
      })
    })

    pointerEvents.focusUI(ourNodeNameToUI.get(rootNodeId))
    onTransform?.()
  }

  function focusNode(name) {
    const ui = ourNodeNameToUI.get(name)
    if (!ui) return false

    pointerEvents.focusUI(ui)
    scene.renderFrame()
    onTransform?.()
    return true
  }

  function dispose() {
    window.cancelAnimationFrame(raf)
    pointerEvents.dispose()

    if (text.parent) text.parent.removeChild(text)
    text.dispose()

    if (points.parent) points.parent.removeChild(points)
    points.dispose()

    sceneLayerManager.restoreNamedGroup(options.mainGroupName)
    scene.renderFrame()
    onTransform?.()
  }

  function getHighlightedNodes(ui) {
    const highlighted = [{ ...ourNodeNameToUI.get(ui.name), color: MAP_COLORS.primaryHighlight }]

    subgraph.forEachLinkedNode(ui.name, (other) => {
      highlighted.push({
        ...ourNodeNameToUI.get(other.id),
        color: MAP_COLORS.secondaryHighlight,
      })
    })

    return highlighted
  }

  function getHighlightedLinks(ui) {
    const linkUIs = []

    subgraph.forEachLink((link) => {
      const isFirstLevel = link.fromId === ui.name || link.toId === ui.name
      linkUIs.push({
        from: ourNodeNameToUI.get(link.fromId).position,
        to: ourNodeNameToUI.get(link.toId).position,
        color: isFirstLevel ? 0xffffffff : EDGE_COLOR,
        isFirstLevel,
      })
    })

    return linkUIs
  }

  function getBoundingRect() {
    const boundingRect = {
      left: Infinity,
      right: -Infinity,
      top: Infinity,
      bottom: -Infinity,
    }

    subgraph.forEachNode((node) => {
      const { x, y } = layout.getNodePosition(node.id)
      if (x < boundingRect.left) boundingRect.left = x
      if (x > boundingRect.right) boundingRect.right = x
      if (y < boundingRect.top) boundingRect.top = y
      if (y > boundingRect.bottom) boundingRect.bottom = y
    })

    return boundingRect
  }

  function updateNodePositions() {
    let minX = Infinity
    let maxX = -Infinity
    let minY = Infinity
    let maxY = -Infinity

    subgraph.forEachNode((node) => {
      const pos = layout.getNodePosition(node.id)
      const ui = ourNodeNameToUI.get(node.id)

      ui.position[0] = pos.x
      ui.position[1] = pos.y

      if (pos.x < minX) minX = pos.x
      if (pos.x > maxX) maxX = pos.x
      if (pos.y < minY) minY = pos.y
      if (pos.y > maxY) maxY = pos.y

      points.update(ui.id, ui)
    })

    return (maxX - minX) * (maxY - minY)
  }

  function rememberOriginalPositions() {
    subgraph.forEachNode((node) => {
      const ui = nodeNameToUI.get(node.id)
      const ourUI = {
        position: copyPosition(ui.position),
        color: MAP_COLORS.tertiaryNode,
        size: ui.size,
        id: ourNodeNameToUI.size,
        name: ui.name,
      }

      ourNodeNameToUI.set(ui.name, ourUI)
      points.add(ourUI)
      layout.setNodePosition(node.id, ourUI.position[0], ourUI.position[1])
    })
  }

  function getRootNodeId() {
    let root = null

    subgraph.forEachNode((node) => {
      if (node.data?.isRoot) {
        root = node.id
        return true
      }
      return false
    })

    if (!root) {
      throw new Error('Root node is missing in the related view')
    }

    return root
  }
}
