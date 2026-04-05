import { ColorAttribute, GLCollection, InstancedAttribute, defineProgram } from 'w-gl'
import earcut from 'earcut'

export class PointCollection extends GLCollection {
  constructor(gl) {
    const program = defineProgram({
      gl,
      vertex: `
  uniform mat4 modelViewProjection;
  uniform float opacity;
  uniform float cameraDistance;

  attribute float size;
  attribute vec3 position;
  attribute vec4 color;
  attribute vec2 point;

  varying vec4 vColor;
  varying vec2 vPoint;

  void main() {
    gl_Position = modelViewProjection * vec4(position + vec3(point * size, 0.0), 1.0);
    vColor = color.abgr;
    vColor[3] *= opacity * (1.0 - smoothstep(0.0, 1.0, cameraDistance / (3000.0 * size)));
    vPoint = point;
  }`,
      fragment: `
  precision highp float;
  varying vec4 vColor;
  varying vec2 vPoint;

  void main() {
    float dist = length(vPoint);
    if (dist >= 0.5) discard;
    gl_FragColor = vColor;
  }`,
      attributes: {
        color: new ColorAttribute(),
      },
      instanced: {
        point: new InstancedAttribute([
          -0.5, -0.5, -0.5, 0.5, 0.5, 0.5,
          0.5, 0.5, 0.5, -0.5, -0.5, -0.5,
        ]),
      },
      preDrawHook() {
        return `gl.enable(gl.DEPTH_TEST);
        gl.depthFunc(gl.LEQUAL);`
      },
      postDrawHook() {
        return 'gl.disable(gl.DEPTH_TEST);'
      },
    })

    super(program)
    this.opacity = 1
    this.hidden = false
  }

  hide() {
    this.hidden = true
  }

  show() {
    this.hidden = false
  }

  draw(gl, drawContext) {
    if (this.hidden) return

    if (!this.uniforms) {
      this.uniforms = {
        modelViewProjection: this.modelViewProjection,
        opacity: this.opacity,
      }
    }

    this.uniforms.opacity = this.opacity
    this.uniforms.cameraDistance = drawContext.view.position[2]
    this.program.draw(this.uniforms)
  }

  clear() {
    this.program.setCount(0)
  }
}

export class LineCollection extends GLCollection {
  constructor(gl, options) {
    const program = defineProgram({
      gl,
      vertex: `
uniform mat4 modelViewProjection;
uniform float width;

attribute vec3 from, to;
attribute vec2 point;
attribute vec4 color;
varying vec4 vColor;

void main() {
  vec2 xBasis = normalize(to - from).xy;
  vec2 yBasis = vec2(-xBasis.y, xBasis.x);
  vec4 clip0 = modelViewProjection * vec4(from.xy + width * yBasis * point.x, from.z, 1.0);
  vec4 clip1 = modelViewProjection * vec4(to.xy + width * yBasis * point.x, to.z, 1.0);
  gl_Position = mix(clip0, clip1, point.y);
  vColor = color;
}`,
      fragment: `
precision highp float;
varying vec4 vColor;

void main() {
  gl_FragColor = vColor.abgr;
}`,
      attributes: {
        color: new ColorAttribute(),
      },
      instanced: {
        point: new InstancedAttribute([
          -0.5, 0, -0.5, 1, 0.5, 1,
          -0.5, 0, 0.5, 1, 0.5, 0,
        ]),
      },
    })

    super(program)
    this.width = (options && options.width) || 1
  }

  draw() {
    if (!this.uniforms) {
      this.uniforms = {
        modelViewProjection: this.modelViewProjection,
        width: this.width,
      }
    }

    this.uniforms.width = this.width
    this.program.draw(this.uniforms)
  }

  clear() {
    this.program.setCount(0)
  }
}

export class PolyLineCollection extends GLCollection {
  constructor(gl, options = {}) {
    const program = defineProgram({
      gl,
      debug: options.debug,
      vertex: `
  uniform mat4 modelViewProjection;
  uniform float opacity;

  attribute vec2 point;
  attribute vec4 color;
  varying vec4 vColor;

  void main() {
    gl_Position = modelViewProjection * vec4(point, -1.0, 1.0);
    vColor = color.abgr;
    vColor[3] *= opacity;
  }`,
      fragment: `
  precision highp float;
  varying vec4 vColor;

  void main() {
    gl_FragColor = vColor;
  }`,
      attributes: {
        color: new ColorAttribute(),
      },
    })

    super(program)
    this.opacity = options.opacity === undefined ? 1 : options.opacity
    this.color = options.color || 0x000000ff
  }

  draw() {
    if (!this.uniforms) {
      this.uniforms = {
        modelViewProjection: this.modelViewProjection,
        opacity: this.opacity,
      }
    }

    this.uniforms.opacity = this.opacity
    this.program.draw(this.uniforms)
  }

  clear() {
    this.program.setCount(0)
  }

  addPolygon({ polygon, color }) {
    const flatPolygon = polygon.flat()
    const triangles = earcut(flatPolygon)

    for (let i = 0; i < triangles.length; i += 1) {
      const index = triangles[i] * 2
      this.add({
        point: [flatPolygon[index], flatPolygon[index + 1]],
        color: color || this.color,
      })
    }

    for (let i = 0; i < 3; i += 1) {
      this.add({
        point: [0, 0],
        color: 0x0,
      })
    }
  }
}
