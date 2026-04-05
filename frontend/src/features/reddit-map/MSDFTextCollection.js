import { GLCollection, InstancedAttribute, defineProgram } from 'w-gl'

export default class MSDFTextCollection extends GLCollection {
  constructor(gl, options = {}) {
    gl.getExtension('OES_standard_derivatives')

    super(getTextProgram(gl, options))

    const image = (this.msdfImage = new Image())
    image.crossOrigin = 'Anonymous'

    this.isReady = false
    this.queue = []
    this.fontSize = options.fontSize || 2
    this.opacity = options.opacity !== undefined ? options.opacity : 1
    this.fontInfo = null

    const fontPath = options.fontPath || '/reddit-map-fonts'
    fetch(`${fontPath}/Roboto.json`, { mode: 'cors' })
      .then((response) => response.json())
      .then((fontInfo) => {
        this.fontInfo = fontInfo
        this.alphabet = new Map()
        fontInfo.chars.forEach((char) => {
          this.alphabet.set(String.fromCharCode(char.id), char)
        })

        this.msdfImage.onload = () => {
          this.program.setTextureCanvas('msdf', this.msdfImage)
          this.isReady = true
          this.sdfTextureWidth = image.width
          this.sdfTextureHeight = image.height

          this.queue.forEach((queuedText) => this.addText(queuedText))
          this.queue = []
        }

        this.msdfImage.src = `${fontPath}/Roboto0.png`
      })
  }

  clear() {
    this.queue = []
    this.program.setCount(0)
  }

  draw(gl, drawContext) {
    if (!this.uniforms) {
      this.uniforms = {
        modelViewProjection: this.modelViewProjection,
        color: [0.94, 0.94, 0.94, 1.0],
        bias: 0.5,
        opacity: this.opacity,
      }
    }

    this.uniforms.cameraDistance = drawContext.view.position[2]
    this.uniforms.opacity = this.opacity

    this.uniforms.color[0] = 0.16
    this.uniforms.color[1] = 0.29
    this.uniforms.color[2] = 0.53
    this.uniforms.color[3] = 0.84
    this.uniforms.bias = 0.35
    this.program.draw(this.uniforms)

    this.uniforms.color[0] = 0.96
    this.uniforms.color[1] = 0.95
    this.uniforms.color[2] = 0.92
    this.uniforms.color[3] = 1
    this.uniforms.bias = 0.5
    this.program.draw(this.uniforms)
  }

  addText(textInfo) {
    if (!this.isReady) {
      this.queue.push(textInfo)
      return
    }

    const { text, x = 0, y = 0, z = 0 } = textInfo
    if (text === undefined) {
      throw new Error(`Text is not defined in ${JSON.stringify(textInfo)}`)
    }

    let dx = 0
    let fontSize = textInfo.fontSize || this.fontSize

    if (textInfo.limit !== undefined) {
      let width = 0
      for (const char of text) {
        const sdfPos = this.alphabet.get(char)
        if (!sdfPos) continue
        width += sdfPos.xadvance
      }

      fontSize = (textInfo.limit * this.fontInfo.info.size) / width
    }

    const scale = fontSize / this.fontInfo.info.size

    if (textInfo.cx !== undefined) {
      let width = 0
      for (const char of text) {
        const sdfPos = this.alphabet.get(char)
        if (!sdfPos) continue
        width += sdfPos.xadvance
      }

      dx -= width * textInfo.cx * scale
    }

    if (textInfo.cy !== undefined) {
      y += fontSize * textInfo.cy
    }

    for (const char of text) {
      const sdfPos = this.alphabet.get(char)
      if (!sdfPos) continue

      this.add({
        position: [x + dx, y - sdfPos.yoffset * scale, z],
        charSize: [
          (fontSize * sdfPos.width) / 42,
          (-fontSize * sdfPos.height) / 42,
          fontSize,
        ],
        texturePosition: [
          sdfPos.x / this.sdfTextureWidth,
          1 - sdfPos.y / this.sdfTextureHeight,
          sdfPos.width / this.sdfTextureWidth,
          -sdfPos.height / this.sdfTextureHeight,
        ],
      })

      dx += sdfPos.xadvance * scale
    }

    if (this.scene) this.scene.renderFrame()
  }
}

function getTextProgram(gl, options) {
  return defineProgram({
    capacity: options.capacity || 1,
    buffer: options.buffer,
    debug: options.debug,
    gl,
    vertex: `
  uniform mat4 modelViewProjection;
  uniform vec4 color;
  uniform float cameraDistance;

  attribute vec3 position;
  attribute vec2 point;
  attribute vec3 charSize;
  attribute vec4 texturePosition;

  varying vec4 vColor;
  varying vec2 vPoint;

  void main() {
    gl_Position = modelViewProjection * vec4(position + vec3(vec2(point.x, point.y) * charSize.xy, position.z), 1.0);
    vPoint = texturePosition.xy + point * texturePosition.zw;
    vColor = color;
    vColor[3] *= (1.0 - smoothstep(0.0, 1.0, cameraDistance / (5000.0 * charSize.z)));
  }`,
    fragment: `
#ifdef GL_OES_standard_derivatives
#extension GL_OES_standard_derivatives : enable
#endif
  precision highp float;
  varying vec2 vPoint;
  varying vec4 vColor;

  uniform float bias;
  uniform float opacity;
  uniform sampler2D msdf;

  float median(float r, float g, float b) {
    return max(min(r, g), min(max(r, g), b));
  }

  void main() {
    vec3 sample = texture2D(msdf, vPoint).rgb;
    float sigDist = median(sample.r, sample.g, sample.b) - bias;
    float alpha = clamp(sigDist / fwidth(sigDist) + bias, 0.0, 1.0);
    gl_FragColor = vec4(vColor.rgb, vColor.a * alpha * opacity);
  }`,
    instanced: {
      point: new InstancedAttribute([
        0, 0,
        1, 0,
        1, 1,
        1, 1,
        0, 0,
        0, 1,
      ]),
    },
  })
}
