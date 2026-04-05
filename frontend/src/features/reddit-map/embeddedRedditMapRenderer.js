import createGraph from 'ngraph.graph'
import { getElementFillColor } from 'streaming-svg-parser'
import { createScene } from 'w-gl'

import { PointCollection } from './collections.js'
import TextCollection from './MSDFTextCollection.js'
import createPointerEventsHandler from './pointerEventsHandler.js'
import createSceneLayerManager from './sceneLayerManager.js'
import createSubgraphVisualizer from './subgraphVisualizer.js'
import createSVGLoader from './svgLoader.js'
import {
  LAYER_LEVELS,
  MAP_COLORS,
  NAMED_GROUPS,
  createFuzzySearcher,
  createTransformParser,
  debounce,
  finiteNumber,
  formatNumber,
  getComplimentaryColor,
  getNumericAttribute,
  getTextAttribute,
  toSceneViewBox,
} from './utils.js'

export const DEFAULT_REDDIT_MAP_GRAPH_URL =
  'https://anvaka.github.io/map-of-reddit-data/v3/graph.svg'
const DEFAULT_RELATIONSHIP_COLOR = 0x7fa8d0aa
const INITIAL_OVERVIEW_SCALE = 0.18
const ZOOM_IN_FACTOR = 0.78
const ZOOM_OUT_FACTOR = 1 / ZOOM_IN_FACTOR
const MIN_VIEWBOX_SPAN = 8

export default function createEmbeddedRedditMapRenderer(canvas, callbacks = {}) {
  const scene = initScene()
  const nodes = new PointCollection(scene.getGL())
  const text = new TextCollection(scene.getGL(), {
    fontPath: '/reddit-map-fonts',
    fontSize: 2,
    opacity: 1,
  })

  const fuzzySearcher = createFuzzySearcher()
  const sceneLayerManager = createSceneLayerManager(scene)
  const nodeNameToUI = new Map()
  const normalizedNodeNameToGraphName = new Map()
  const nodesByComponent = new Map()
  const complimentaryColor = new Map()

  let loader = null
  let subgraphVisualizer = null
  let currentTransform = createTransformParser()
  let viewBox = null
  let defaultOverviewBox = null
  let fullMapBounds = null
  let currentFocusedSubreddit = null
  let currentSubgraphRoot = null

  sceneLayerManager.addToLayer(nodes, LAYER_LEVELS.nodes)
  sceneLayerManager.addToLayer(text, LAYER_LEVELS.text)

  sceneLayerManager.addToNamedGroup(nodes, NAMED_GROUPS.main)
  sceneLayerManager.addToNamedGroup(text, NAMED_GROUPS.main)

  const setProgressDebounced = debounce((status) => callbacks.onStatus?.(status), 100)
  const pointerEvents = createPointerEventsHandler(sceneLayerManager, {
    elementsGroupName: NAMED_GROUPS.main,
    onTransform: () => {
      if (!subgraphVisualizer) {
        callbacks.onViewChange?.()
      }
    },
    getGraph: () => loader?.getGraph(),
    getHighlightedNodes,
    getHighlightedLinks,
    onHover: callbacks.onHover,
    onFocus(ui) {
      currentFocusedSubreddit = ui?.name || null
      callbacks.onFocus?.(ui ? createInspectorState(ui.name) : null)
    },
  })

  return {
    loadGraph,
    dispose,
    focusNode,
    clearFocus,
    search(query, limit = 10) {
      return fuzzySearcher.find(extractLookupQuery(query), limit)
    },
    showRelated,
    exitSubgraphMode,
    resetView,
    zoomIn,
    zoomOut,
    getNeighbors,
    getCurrentFocus() {
      return currentFocusedSubreddit
    },
    isSubgraphActive() {
      return Boolean(subgraphVisualizer)
    },
  }

  async function loadGraph(path = DEFAULT_REDDIT_MAP_GRAPH_URL) {
    resetGraphState()

    loader = createSVGLoader(path, {
      onElementStart: handleElementStart,
      onElementEnd: handleElementEnd,
      onStatus: callbacks.onStatus,
      onReady({ nodeCount, linkCount, elapsedMs }) {
        callbacks.onReady?.({
          nodeCount,
          linkCount,
          elapsedMs,
        })
        callbacks.onStatus?.({
          phase: 'ready',
          message: `Loaded ${formatNumber(nodeCount)} communities`,
        })
      },
      onError: callbacks.onError,
    })

    await loader.load()
  }

  function dispose() {
    loader?.dispose()
    if (subgraphVisualizer) {
      subgraphVisualizer.dispose()
      subgraphVisualizer = null
    }
    pointerEvents.dispose()
    scene.dispose()
  }

  function clearFocus() {
    currentFocusedSubreddit = null
    pointerEvents.focusUI(null)
    callbacks.onHover?.(null)
  }

  function focusNode(nodeName) {
    const resolvedNodeName = resolveNodeName(nodeName)
    if (!resolvedNodeName) return false

    if (subgraphVisualizer) {
      if (subgraphVisualizer.hasNode(resolvedNodeName)) {
        subgraphVisualizer.focusNode(resolvedNodeName)
        callbacks.onFocus?.(createInspectorState(resolvedNodeName))
        return true
      }

      exitSubgraphMode(false)
    }

    const ui = lookAtNode(resolvedNodeName)
    if (!ui) return false

    pointerEvents.focusUI(ui)
    scene.renderFrame()
    return true
  }

  function showRelated(nodeName) {
    const resolvedNodeName = resolveNodeName(nodeName)
    if (!resolvedNodeName || !loader?.getGraph()) return false

    const subgraph = buildRelatedSubgraph(resolvedNodeName)
    pointerEvents.setPaused(true)

    if (subgraphVisualizer) {
      subgraphVisualizer.dispose()
      subgraphVisualizer = null
    }

    currentSubgraphRoot = resolvedNodeName
    callbacks.onModeChange?.({
      isSubgraphActive: true,
      root: resolvedNodeName,
    })
    callbacks.onStatus?.({
      phase: 'subgraph',
      message: 'Shaping related communities...',
    })

    subgraphVisualizer = createSubgraphVisualizer({
      subgraph,
      sceneLayerManager,
      nodeNameToUI,
      mainGroupName: NAMED_GROUPS.main,
      onHover: callbacks.onHover,
      onStatus: callbacks.onStatus,
      onFocus: (ui) => {
        currentFocusedSubreddit = ui?.name || null
        callbacks.onFocus?.(ui ? createInspectorState(ui.name) : null)
      },
    })

    subgraphVisualizer.run()
    return true
  }

  function exitSubgraphMode(refocusRoot = true) {
    if (!subgraphVisualizer) return

    const rootToRestore = currentSubgraphRoot
    subgraphVisualizer.dispose()
    subgraphVisualizer = null
    pointerEvents.setPaused(false)
    currentSubgraphRoot = null
    callbacks.onModeChange?.({
      isSubgraphActive: false,
      root: null,
    })

    if (refocusRoot && rootToRestore) {
      focusNode(rootToRestore)
      return
    }

    resetView()
  }

  function resetView() {
    if (subgraphVisualizer) {
      subgraphVisualizer.resetView()
      return
    }

    if (!defaultOverviewBox) return
    scene.setViewBox(defaultOverviewBox)
    scene.renderFrame()
  }

  function zoomIn() {
    zoomView(ZOOM_IN_FACTOR)
  }

  function zoomOut() {
    zoomView(ZOOM_OUT_FACTOR)
  }

  function getNeighbors(subreddit, limit = 18) {
    const graph = loader?.getGraph()
    const resolvedNodeName = resolveNodeName(subreddit)
    if (!graph || !resolvedNodeName) return []

    const neighbors = []
    graph.forEachLinkedNode(resolvedNodeName, (otherNode, link) => {
      neighbors.push({
        name: otherNode.id,
        weight: Number(link?.data || 0),
      })
    })

    neighbors.sort((left, right) => {
      if (right.weight !== left.weight) return right.weight - left.weight
      return left.name.localeCompare(right.name)
    })

    return neighbors.slice(0, limit).map((entry) => entry.name)
  }

  function createInspectorState(name) {
    const neighbors = getNeighbors(name, Number.MAX_SAFE_INTEGER)
    return {
      name,
      neighbors: neighbors.slice(0, 18),
      totalNeighbors: neighbors.length,
      isSubgraphActive: Boolean(subgraphVisualizer),
      subgraphRoot: currentSubgraphRoot,
    }
  }

  function getHighlightedNodes(ui) {
    const graph = loader?.getGraph()
    if (!graph) return []

    const neighbors = nodesByComponent.get(ui.componentId)
    const highlightedNode = { ...nodeNameToUI.get(ui.name), color: MAP_COLORS.primaryHighlight }
    const nodeUIs = [highlightedNode]

    graph.forEachLinkedNode(ui.name, (other) => {
      if (!nodeNameToUI.has(other.id)) return
      nodeUIs.push({
        ...nodeNameToUI.get(other.id),
        color: MAP_COLORS.secondaryHighlight,
      })
      if (!neighbors?.has(other.id)) return
    })

    return nodeUIs
  }

  function getHighlightedLinks(ui) {
    const graph = loader?.getGraph()
    if (!graph) return []

    const maxLinks = 10
    const neighbors = nodesByComponent.get(ui.componentId)
    const secondaryLinkColor = complimentaryColor.get(ui.componentId) || DEFAULT_RELATIONSHIP_COLOR
    const linkUIs = []

    neighbors?.forEach((neighborId) => {
      let idx = 0
      graph.forEachLinkedNode(neighborId, (other) => {
        if (!neighbors.has(other.id)) return

        const isFirstLevel = neighborId === ui.name || other.id === ui.name
        if (idx > maxLinks && !isFirstLevel) return

        linkUIs.push({
          from: nodeNameToUI.get(neighborId).position,
          to: nodeNameToUI.get(other.id).position,
          color: isFirstLevel ? 0xffffffff : secondaryLinkColor,
          isFirstLevel,
        })

        idx += 1
      })
    })

    return linkUIs
  }

  function lookAtNode(subreddit) {
    const ui = nodeNameToUI.get(subreddit)
    if (!ui) return null

    const [x, y] = ui.position
    let size = ui.size || 10
    size *= 2
    scene.setViewBox({
      left: x - size,
      top: y - size,
      right: x + size,
      bottom: y + size,
    })

    return ui
  }

  function buildRelatedSubgraph(subreddit) {
    const graph = loader.getGraph()
    const subgraph = createGraph()
    const subgraphNodes = new Set()

    subgraph.addNode(subreddit, { isRoot: true })
    addNeighbors(subreddit, subgraphNodes)

    Array.from(subgraphNodes).forEach((node) => {
      addNeighbors(node, subgraphNodes)
    })

    subgraphNodes.forEach((node) => {
      const addedNode = subgraph.getNode(node)
      if (!addedNode || !addedNode.data) {
        const isFirstChild = Boolean(
          graph.hasLink(node, subreddit) || graph.hasLink(subreddit, node),
        )
        subgraph.addNode(node, {
          isFirstChild,
          size: nodeNameToUI.get(node)?.size || 4,
        })
      }

      graph.forEachLinkedNode(node, (otherNode, link) => {
        if (!subgraphNodes.has(otherNode.id)) return
        if (subgraph.hasLink(link.fromId, link.toId)) return

        const isRootLevel = link.fromId === subreddit || link.toId === subreddit
        subgraph.addLink(link.fromId, link.toId, { isRootLevel })
      })
    })

    return subgraph

    function addNeighbors(node, neighborsSet) {
      graph.forEachLinkedNode(node, (otherNode) => {
        neighborsSet.add(otherNode.id)
      })
    }
  }

  function resetGraphState() {
    loader?.dispose()

    if (subgraphVisualizer) {
      subgraphVisualizer.dispose()
      subgraphVisualizer = null
    }

    pointerEvents.setPaused(false)
    pointerEvents.reset()
    nodeNameToUI.clear()
    normalizedNodeNameToGraphName.clear()
    nodesByComponent.clear()
    complimentaryColor.clear()
    fuzzySearcher.clear()
    currentTransform = createTransformParser()
    currentFocusedSubreddit = null
    currentSubgraphRoot = null
    viewBox = null
    defaultOverviewBox = null
    fullMapBounds = null

    nodes.clear()
    text.clear()
    callbacks.onHover?.(null)
    callbacks.onFocus?.(null)
    callbacks.onModeChange?.({
      isSubgraphActive: false,
      root: null,
    })

    scene.renderFrame()
  }

  function handleElementStart(element) {
    if (element.tagName === 'svg') {
      const viewBoxArr = (element.attributes.get('viewBox') || '0 0 1024 1024')
        .split(' ')
        .map((x) => Number.parseFloat(x))
        .filter(finiteNumber)

      if (viewBoxArr.length !== 4) {
        throw new Error(`Unknown viewBox definition: ${element.attributes.get('viewBox')}`)
      }

      viewBox = {
        left: viewBoxArr[0],
        top: viewBoxArr[1],
        width: viewBoxArr[2],
        height: viewBoxArr[3],
      }

      pointerEvents.setViewBox(viewBox)
      fullMapBounds = toSceneViewBox(viewBox)
      defaultOverviewBox = scaleViewBox(toSceneViewBox(viewBox), INITIAL_OVERVIEW_SCALE)
      scene.setViewBox(defaultOverviewBox)
      return
    }

    if (element.tagName === 'path') {
      addBoundary(element)
      return
    }

    if (element.tagName === 'circle') {
      addNode(element)
      return
    }

    const transform = element.attributes.get('transform')
    if (transform) {
      currentTransform.pushTransform(transform)
    }
  }

  function handleElementEnd(element) {
    const transform = element.attributes.get('transform')
    if (transform) {
      currentTransform.popTransform(transform)
    }
  }

  function addNode(el) {
    const x = getNumericAttribute(el, 'cx', 0)
    const y = transformY(getNumericAttribute(el, 'cy', 0))
    const r = getNumericAttribute(el, 'r')
    let nodeName = getTextAttribute(el, 'id')

    if (!nodeName) return
    if (nodeName[0] === '_') nodeName = nodeName.slice(1)
    if (nodeNameToUI.has(nodeName)) return

    const componentId = getTextAttribute(el.parent, 'id').replace(/^_/, '')
    let componentNodes = nodesByComponent.get(componentId)
    if (!componentNodes) {
      componentNodes = new Set()
      nodesByComponent.set(componentId, componentNodes)
    }
    componentNodes.add(nodeName)

    const position = currentTransform.transform(x, y)
    const ui = {
      componentId,
      position,
      color: MAP_COLORS.tertiaryNode,
      size: r * 2,
      id: nodeNameToUI.size,
      name: nodeName,
    }

    nodeNameToUI.set(nodeName, ui)
    normalizedNodeNameToGraphName.set(toLookupKey(nodeName), nodeName)
    pointerEvents.addNode(ui)
    nodes.add(ui)
    text.addText({
      x: position[0],
      y: position[1] - r,
      text: nodeName,
      limit: 3.14 * r,
      cx: 0.5,
    })
    fuzzySearcher.addWord(nodeName)

    setProgressDebounced({
      phase: 'geometry',
      message: `Loaded ${formatNumber(nodeNameToUI.size)} subreddits...`,
    })

    scene.renderFrame()
  }

  function transformY(y) {
    return viewBox.height + viewBox.top - y
  }

  function addBoundary(el) {
    const id = (el.attributes.get('id') || '').replace(/^_/, '')
    const color = parseBoundaryColor(el)
    complimentaryColor.set(id, getComplimentaryColor(color))
  }

  function extractLookupQuery(query) {
    if (typeof query !== 'string') return ''

    return query
      .split('+')[0]
      .trim()
      .replace(/^\/?r\//i, '')
  }

  function toLookupKey(query) {
    return extractLookupQuery(query).toLowerCase()
  }

  function resolveNodeName(nodeName) {
    const query = extractLookupQuery(nodeName)
    if (!query) return null

    if (nodeNameToUI.has(query)) return query
    return normalizedNodeNameToGraphName.get(query.toLowerCase()) || null
  }

  function zoomView(scaleFactor) {
    const currentBounds = getCurrentViewBox()
    if (!currentBounds) return

    scene.setViewBox(clampViewBox(scaleViewBox(currentBounds, scaleFactor)))
    scene.renderFrame()
  }

  function getCurrentViewBox() {
    const drawContext = scene.getDrawContext()
    if (!drawContext?.width || !drawContext?.height) return null

    const topLeft = scene.getSceneCoordinate(0, 0)
    const bottomRight = scene.getSceneCoordinate(drawContext.width, drawContext.height)

    return {
      left: Math.min(topLeft[0], bottomRight[0]),
      top: Math.min(topLeft[1], bottomRight[1]),
      right: Math.max(topLeft[0], bottomRight[0]),
      bottom: Math.max(topLeft[1], bottomRight[1]),
    }
  }

  function clampViewBox(bounds) {
    const fallbackBounds = defaultOverviewBox || fullMapBounds
    if (!fallbackBounds) return bounds

    const fullBounds = fullMapBounds || fallbackBounds
    const maxWidth = Math.max(fullBounds.right - fullBounds.left, MIN_VIEWBOX_SPAN)
    const maxHeight = Math.max(fullBounds.bottom - fullBounds.top, MIN_VIEWBOX_SPAN)
    const width = Math.min(Math.max(bounds.right - bounds.left, MIN_VIEWBOX_SPAN), maxWidth)
    const height = Math.min(Math.max(bounds.bottom - bounds.top, MIN_VIEWBOX_SPAN), maxHeight)
    const fallbackCenterX = (fallbackBounds.left + fallbackBounds.right) / 2
    const fallbackCenterY = (fallbackBounds.top + fallbackBounds.bottom) / 2
    const minCenterX = fullBounds.left + width / 2
    const maxCenterX = fullBounds.right - width / 2
    const minCenterY = fullBounds.top + height / 2
    const maxCenterY = fullBounds.bottom - height / 2
    const centerX =
      minCenterX > maxCenterX
        ? fallbackCenterX
        : clamp((bounds.left + bounds.right) / 2, minCenterX, maxCenterX)
    const centerY =
      minCenterY > maxCenterY
        ? fallbackCenterY
        : clamp((bounds.top + bounds.bottom) / 2, minCenterY, maxCenterY)

    return {
      left: centerX - width / 2,
      right: centerX + width / 2,
      top: centerY - height / 2,
      bottom: centerY + height / 2,
    }
  }

  function parseBoundaryColor(el) {
    // Preserve cluster-derived colors for relationship lines without painting
    // the legacy filled map polygons behind the nodes.
    const fillColor = getElementFillColor(el)
    return (fillColor[0] << 24) | (fillColor[1] << 16) | (fillColor[2] << 8) | 0xff
  }

  function initScene() {
    const sceneInstance = createScene(canvas, {
      allowPinchRotation: false,
      near: 10,
      minZoom: 50,
      useDeviceOrientation: false,
    })

    sceneInstance.setClearColor(0, 0, 0, 0)
    sceneInstance.setViewBox({
      left: -500,
      top: -500,
      right: 500,
      bottom: 500,
    })

    return sceneInstance
  }

  function scaleViewBox(bounds, scale) {
    const centerX = (bounds.left + bounds.right) / 2
    const centerY = (bounds.top + bounds.bottom) / 2
    const width = (bounds.right - bounds.left) * scale
    const height = (bounds.bottom - bounds.top) * scale

    return {
      left: centerX - width / 2,
      right: centerX + width / 2,
      top: centerY - height / 2,
      bottom: centerY + height / 2,
    }
  }

  function clamp(value, min, max) {
    return Math.min(Math.max(value, min), max)
  }
}
