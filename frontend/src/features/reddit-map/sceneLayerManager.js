export default function createSceneLayerManager(scene) {
  const namedGroups = new Map()

  return {
    addToLayer,
    addToNamedGroup,
    hideNamedGroup,
    restoreNamedGroup,
    getNamedGroup(groupName) {
      return namedGroups.get(groupName)
    },
    getScene() {
      return scene
    },
  }

  function restoreNamedGroup(groupName) {
    const group = namedGroups.get(groupName)
    if (!group) throw new Error(`No such group: ${groupName}`)
    if (!group.isHidden) return

    group.isHidden = false
    group.elements.forEach((element) => {
      addToLayer(element, element.layer)
    })
  }

  function addToNamedGroup(element, groupName) {
    let group = namedGroups.get(groupName)
    if (!group) {
      group = {
        elements: [],
        isHidden: false,
      }
      namedGroups.set(groupName, group)
    }

    group.elements.push(element)
  }

  function hideNamedGroup(groupName) {
    const group = namedGroups.get(groupName)
    if (!group) throw new Error(`No group with such name: ${groupName}`)
    if (group.isHidden) return

    group.isHidden = true
    group.elements.forEach((element) => {
      if (element.parent) {
        element.parent.removeChild(element)
      }
    })
  }

  function addToLayer(element, layerIndex) {
    element.layer = layerIndex

    const rootElement = scene.getRoot()
    let lastElementWithLowerLayerIndex = null

    rootElement.children.forEach((child) => {
      let layer = child.layer
      if (layer === undefined) layer = 0
      if (layer <= layerIndex) {
        lastElementWithLowerLayerIndex = child
      }
    })

    if (lastElementWithLowerLayerIndex) {
      rootElement.insertChildAfter(element, lastElementWithLowerLayerIndex)
      return
    }

    rootElement.appendChild(element, true)
  }
}
