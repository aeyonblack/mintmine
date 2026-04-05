import createGraph from 'ngraph.graph'
import { createStreamingSVGParser } from 'streaming-svg-parser'

import { formatNumber, resolveGraphAssetUrl } from './utils.js'

export default function createSVGLoader(url, options = {}) {
  let disposed = false
  const graph = createGraph()
  const parseSVGAsync = createStreamingSVGParser(notifyTagOpen, notifyTagClose, true)

  return {
    load,
    dispose,
    getGraph() {
      return graph
    },
  }

  async function load() {
    const startedAt = window.performance.now()

    try {
      options.onStatus?.({
        phase: 'geometry',
        message: 'Loading subreddit map geometry...',
      })

      const response = await fetch(url, { mode: 'cors' })
      if (!response.ok || !response.body) {
        throw new Error('Failed to load subreddit map geometry')
      }

      const fetchReader = response.body.getReader()
      const decoder = new TextDecoder()

      while (true) {
        const progress = await fetchReader.read()
        if (disposed) return graph

        const chunk =
          (progress.value !== undefined && decoder.decode(progress.value, { stream: !progress.done })) || ''

        await parseSVGAsync(chunk)

        if (progress.done) break
      }

      options.onStatus?.({
        phase: 'index',
        message: 'Loading subreddit index...',
      })

      const labels = await loadLabels()

      options.onStatus?.({
        phase: 'relationships',
        message: 'Loading relationship edges...',
      })

      await loadLinks(labels)

      if (disposed) return graph

      options.onReady?.({
        graph,
        nodeCount: labels.length,
        linkCount: graph.getLinkCount(),
        elapsedMs: window.performance.now() - startedAt,
      })

      return graph
    } catch (error) {
      if (!disposed) {
        options.onError?.(
          error instanceof Error ? error : new Error('Unable to load subreddit map data'),
        )
      }

      throw error
    }
  }

  function dispose() {
    disposed = true
  }

  async function loadLabels() {
    const response = await fetch(resolveGraphAssetUrl(url, 'node-ids.txt'), { mode: 'cors' })
    if (!response.ok) {
      throw new Error('Failed to load subreddit index')
    }

    const labels = (await response.text())
      .split('\n')
      .map((label) => label.trim())
      .filter(Boolean)

    labels.forEach((label) => graph.addNode(label))

    return labels
  }

  async function loadLinks(labels) {
    let fromId
    let prevBuffer
    let weight = 1
    let lastProgressAt = 0

    const response = await fetch(resolveGraphAssetUrl(url, 'links.bin'), { mode: 'cors' })
    if (!response.ok || !response.body) {
      throw new Error('Failed to load subreddit relationship data')
    }

    const fetchReader = response.body.getReader()

    while (true) {
      const progress = await fetchReader.read()
      if (disposed) return

      let chunk = progress.value
      if (chunk && prevBuffer) {
        const merged = new Uint8Array(prevBuffer.byteLength + chunk.byteLength)
        merged.set(prevBuffer, 0)
        merged.set(chunk, prevBuffer.byteLength)
        chunk = merged
        prevBuffer = undefined
      }

      if (chunk) {
        const lastAvailableByte = Math.floor(chunk.byteLength / 4) * 4
        if (chunk.byteLength % 4 !== 0) {
          prevBuffer = chunk.slice(lastAvailableByte)
        }

        const view = new DataView(chunk.buffer, chunk.byteOffset, lastAvailableByte)
        for (let i = 0; i < lastAvailableByte; i += 4) {
          const linkId = view.getInt32(i, true)
          if (linkId < 0) {
            fromId = -linkId - 1
            weight = 1
            continue
          }

          const toId = linkId - 1
          graph.addLink(labels[fromId], labels[toId], weight)
          weight += 1
        }
      }

      const now = window.performance.now()
      if (now - lastProgressAt > 120) {
        lastProgressAt = now
        options.onStatus?.({
          phase: 'relationships',
          message: `Loaded ${formatNumber(graph.getLinkCount())} relationship records...`,
        })
      }

      if (progress.done) break
    }

    if (prevBuffer) {
      throw new Error('Subreddit relationship stream ended unexpectedly')
    }
  }

  function notifyTagOpen(element) {
    if (!disposed) {
      options.onElementStart?.(element)
    }
  }

  function notifyTagClose(element) {
    if (!disposed) {
      options.onElementEnd?.(element)
    }
  }
}
