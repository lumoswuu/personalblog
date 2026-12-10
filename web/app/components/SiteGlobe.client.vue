<script setup lang="ts">
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

type Marker = { id: string, name: string, lat: number, lng: number }

const props = defineProps<{ markers: Marker[] }>()
const emit = defineEmits<{ select: [id: string] }>()

const host = ref<HTMLDivElement | null>(null)

let renderer: THREE.WebGLRenderer | null = null
let scene: THREE.Scene | null = null
let camera: THREE.PerspectiveCamera | null = null
let controls: OrbitControls | null = null
let observer: ResizeObserver | null = null
let raf = 0
let disposed = false

const markerMeshes: THREE.Object3D[] = []
const raycaster = new THREE.Raycaster()
const pointer = new THREE.Vector2()

/** 经纬度转球面坐标，半径 r */
function latLngToVector3(lat: number, lng: number, r: number) {
  const phi = ((90 - lat) * Math.PI) / 180
  const theta = ((lng + 180) * Math.PI) / 180
  return new THREE.Vector3(
    -r * Math.sin(phi) * Math.cos(theta),
    r * Math.cos(phi),
    r * Math.sin(phi) * Math.sin(theta),
  )
}

/** 加载省级行政区划边界，投影到球面 */
async function loadProvinces(group: THREE.Group) {
  try {
    const response = await fetch('/data/china-provinces.json')
    if (!response.ok || disposed) return
    const data: { rings: [number, number][][] } = await response.json()
    if (disposed) return

    const positions: number[] = []
    for (const ring of data.rings) {
      for (let i = 0; i < ring.length - 1; i += 1) {
        const a = latLngToVector3(ring[i][1], ring[i][0], 1.006)
        const b = latLngToVector3(ring[i + 1][1], ring[i + 1][0], 1.006)
        positions.push(a.x, a.y, a.z, b.x, b.y, b.z)
      }
    }

    const geometry = new THREE.BufferGeometry()
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3))
    group.add(new THREE.LineSegments(
      geometry,
      new THREE.LineBasicMaterial({
        color: 0x3ae6b8,
        transparent: true,
        opacity: 0.58,
      }),
    ))
  } catch {
    // 边界数据加载失败时退化为点阵地球，不影响交互
  }
}

function buildGlobe() {
  const group = new THREE.Group()
  // 让东亚正对镜头
  group.rotation.y = Math.PI * 0.92

  // 球体底色
  const sphere = new THREE.Mesh(
    new THREE.SphereGeometry(1, 64, 64),
    new THREE.MeshBasicMaterial({ color: 0x05090f }),
  )
  group.add(sphere)

  // 点阵大陆（斐波那契均匀分布）
  const count = 3200
  const positions = new Float32Array(count * 3)
  const golden = Math.PI * (3 - Math.sqrt(5))
  for (let i = 0; i < count; i += 1) {
    const y = 1 - (i / (count - 1)) * 2
    const radius = Math.sqrt(1 - y * y)
    const theta = golden * i
    positions[i * 3] = Math.cos(theta) * radius * 1.004
    positions[i * 3 + 1] = y * 1.004
    positions[i * 3 + 2] = Math.sin(theta) * radius * 1.004
  }
  const dotGeometry = new THREE.BufferGeometry()
  dotGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
  group.add(new THREE.Points(
    dotGeometry,
    new THREE.PointsMaterial({
      color: 0x2ee6a8,
      size: 0.0072,
      transparent: true,
      opacity: 0.5,
      sizeAttenuation: true,
    }),
  ))

  // 省级行政区划边界（含台湾），按需加载
  void loadProvinces(group)

  // 地点标记
  props.markers.forEach((marker) => {
    const pos = latLngToVector3(marker.lat, marker.lng, 1.012)

    const pin = new THREE.Mesh(
      new THREE.SphereGeometry(0.02, 16, 16),
      new THREE.MeshBasicMaterial({ color: 0xd8fff0 }),
    )
    pin.position.copy(pos)
    pin.userData.id = marker.id
    group.add(pin)
    markerMeshes.push(pin)

    const pulse = new THREE.Mesh(
      new THREE.SphereGeometry(0.045, 16, 16),
      new THREE.MeshBasicMaterial({
        color: 0x2ee6a8,
        transparent: true,
        opacity: 0.22,
        depthWrite: false,
      }),
    )
    pulse.position.copy(pos)
    pulse.userData.pulse = true
    group.add(pulse)
    markerMeshes.push(pulse)
  })

  return group
}

const onPointerMove = (event: PointerEvent) => handlePointer(event, false)
const onPointerDown = (event: PointerEvent) => handlePointer(event, true)

function handlePointer(event: PointerEvent, isClick: boolean) {
  if (!renderer || !camera) return
  const rect = renderer.domElement.getBoundingClientRect()
  pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1
  pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1
  raycaster.setFromCamera(pointer, camera)

  const hits = raycaster.intersectObjects(markerMeshes, false)
  const hit = hits.find(item => typeof item.object.userData.id === 'string')

  renderer.domElement.style.cursor = hit ? 'pointer' : 'grab'

  if (hit && isClick) {
    emit('select', hit.object.userData.id as string)
  }
}

onMounted(() => {
  if (!host.value) return

  const width = host.value.clientWidth
  const height = host.value.clientHeight

  scene = new THREE.Scene()
  camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 100)
  camera.position.set(0, 0.4, 2.6)

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  renderer.setSize(width, height)
  renderer.domElement.style.cursor = 'grab'
  host.value.appendChild(renderer.domElement)

  const globe = buildGlobe()
  scene.add(globe)

  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.06
  controls.enablePan = false
  controls.minDistance = 2.3
  controls.maxDistance = 4.6
  controls.rotateSpeed = 0.45
  controls.zoomSpeed = 0.6
  controls.autoRotate = false

  renderer.domElement.addEventListener('pointermove', onPointerMove)
  renderer.domElement.addEventListener('pointerdown', onPointerDown)

  observer = new ResizeObserver(([entry]) => {
    if (!camera || !renderer) return
    const { width: w, height: h } = entry.contentRect
    camera.aspect = w / h
    camera.updateProjectionMatrix()
    renderer.setSize(w, h)
  })
  observer.observe(host.value)

  const clock = new THREE.Clock()
  const animate = () => {
    raf = requestAnimationFrame(animate)
    const t = clock.getElapsedTime()
    markerMeshes.forEach((item) => {
      if (item.userData.pulse) {
        const scale = 1 + Math.sin(t * 2.4) * 0.28
        item.scale.setScalar(scale)
      }
    })
    controls?.update()
    if (renderer && scene && camera) renderer.render(scene, camera)
  }
  animate()
})

onBeforeUnmount(() => {
  disposed = true
  cancelAnimationFrame(raf)
  observer?.disconnect()
  controls?.dispose()
  if (renderer) {
    renderer.domElement.removeEventListener('pointermove', onPointerMove)
    renderer.domElement.removeEventListener('pointerdown', onPointerDown)
    renderer.dispose()
    renderer.domElement.remove()
  }
  scene?.traverse((object) => {
    if (object instanceof THREE.Mesh || object instanceof THREE.Points || object instanceof THREE.LineSegments) {
      object.geometry.dispose()
      const material = object.material
      if (Array.isArray(material)) material.forEach(m => m.dispose())
      else material.dispose()
    }
  })
  markerMeshes.length = 0
  renderer = null
  scene = null
  camera = null
  controls = null
})
</script>

<template>
  <div ref="host" class="globe" />
</template>

<style scoped>
.globe {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 320px;
  touch-action: none;
}

.globe :deep(canvas) {
  position: relative;
  display: block;
}
</style>
