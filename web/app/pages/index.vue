<script setup lang="ts">
const { data: projectData } = await useApi<ApiPage<Project>>('/projects/', { featured: 1 })

const projects = computed(() => projectData.value?.results ?? [])

const markers = [
  { id: 'xiamen', name: '厦门', lat: 24.48, lng: 118.09 },
  { id: 'guizhou', name: '贵州', lat: 26.58, lng: 106.71 },
]

const courses = {
  xiamen: {
    id: 'xiamen',
    place: '厦门',
    title: '厦门湾栖息地适宜性分析',
    summary: '基于多源栅格数据构建栖息地适宜性评价模型，完成数据预处理、指标加权叠加到交互地图发布的全流程。',
    tech: ['Python', 'GDAL', 'PostGIS', 'OpenLayers'],
    role: '独立完成空间分析与前端可视化',
    draft: true,
  },
  guizhou: {
    id: 'guizhou',
    place: '贵州',
    title: '贵州山区地形点云处理',
    summary: '对山区激光点云做去噪、配准与地形重建，输出可在浏览器中旋转查看的三维地形页面。',
    tech: ['C++', 'PCL', '点云', 'Three.js'],
    role: '负责点云处理算法与三维可视化',
    draft: true,
  },
}

type CourseKey = keyof typeof courses

const activeId = ref<CourseKey | null>(null)
const active = computed(() => (activeId.value ? courses[activeId.value] : null))

function onSelect(id: string) {
  activeId.value = id as CourseKey
}

useHead({ title: '瞻星揽月' })
</script>

<template>
  <div class="home">
    <section class="hero">
      <div class="globe-layer">
        <ClientOnly>
          <SiteGlobe :markers="markers" @select="onSelect" />
          <template #fallback>
            <div class="globe-fallback" />
          </template>
        </ClientOnly>
      </div>

      <div class="container hero-grid">
        <div class="hero-right">
          <div class="hero-copy">
            <p class="eyebrow">
              <span class="line" />
              地理信息科学 · 2027 届
            </p>
            <h1>
              把空间数据，<br>
              做成<span class="accent">能用的产品</span>。
            </h1>
            <p class="lead">
              我是吴彦祺。做 WebGIS、空间分析与后端工程，
              也用 Three.js 把地图变成可以触摸的东西。
            </p>
            <div class="chips">
              <span>Vue 3</span>
              <span>TypeScript</span>
              <span>Django</span>
              <span>PostGIS</span>
              <span>Three.js</span>
            </div>
            <div class="actions">
              <NuxtLink to="/projects" class="btn primary">查看项目</NuxtLink>
              <NuxtLink to="/posts" class="btn ghost">读博客</NuxtLink>
            </div>
          </div>

          <div class="course-slot">
            <Transition name="panel" mode="out-in">
              <article v-if="active" :key="active.id" class="course">
                <header class="course-head">
                  <div>
                    <p class="course-place">{{ active.place }} · 课程设计</p>
                    <h2>{{ active.title }}</h2>
                  </div>
                  <button class="close" type="button" aria-label="关闭" @click="activeId = null">×</button>
                </header>
                <p class="course-summary">{{ active.summary }}</p>
                <dl class="course-meta">
                  <div>
                    <dt>我的职责</dt>
                    <dd>{{ active.role }}</dd>
                  </div>
                  <div>
                    <dt>技术栈</dt>
                    <dd class="stack">
                      <span v-for="tech in active.tech" :key="tech">{{ tech }}</span>
                    </dd>
                  </div>
                </dl>
                <p v-if="active.draft" class="draft">示例文案，等待替换为真实课设内容</p>
              </article>

              <p v-else key="empty" class="course-empty">
                点击左侧地球上的 <b>厦门</b> 或 <b>贵州</b> 光点，查看课程设计
              </p>
            </Transition>
          </div>
        </div>
      </div>

      <p class="hint">
        <span class="pulse-dot" />
        拖动旋转 · 滚轮缩放
      </p>
    </section>

    <section v-if="projects.length" class="container block">
      <div class="block-head">
        <h2>精选项目</h2>
        <NuxtLink to="/projects">全部 →</NuxtLink>
      </div>
      <ul class="project-list">
        <li v-for="project in projects" :key="project.id" class="project">
          <h3>{{ project.title }}</h3>
          <p>{{ project.summary }}</p>
          <div class="tags">
            <span v-for="tech in project.tech_stack" :key="tech">{{ tech }}</span>
          </div>
        </li>
      </ul>
    </section>
  </div>
</template>

<style scoped>
.hero {
  position: relative;
  display: flex;
  align-items: center;
  min-height: calc(100vh - 62px);
  overflow: hidden;
}

.globe-layer {
  position: absolute;
  top: 50%;
  left: -18vw;
  width: 100vw;
  height: 100vh;
  transform: translateY(-50%);
}

.globe-fallback {
  width: 100%;
  height: 100%;
}

.hero-grid {
  position: relative;
  z-index: 1;
  display: flex;
  justify-content: flex-end;
  width: 100%;
}

.hero-right {
  width: 100%;
  max-width: 440px;
}

.eyebrow {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0 0 18px;
  font-size: 13px;
  color: var(--text-muted);
  letter-spacing: 0.08em;
}

.line {
  width: 28px;
  height: 1px;
  background: var(--brand);
  box-shadow: 0 0 8px var(--glow);
}

h1 {
  margin: 0 0 20px;
  font-size: 48px;
  font-weight: 650;
  line-height: 1.16;
  letter-spacing: -0.03em;
}

.accent {
  color: var(--brand);
  text-shadow: 0 0 30px rgba(46, 230, 168, 0.25);
}

.lead {
  margin: 0 0 24px;
  color: var(--text-muted);
  font-size: 15px;
}

.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 28px;
}

.chips span {
  padding: 3px 11px;
  border: 1px solid var(--border);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.02);
  font-size: 12px;
  color: var(--text-muted);
}

.actions {
  display: flex;
  gap: 12px;
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 42px;
  padding: 0 22px;
  border-radius: 999px;
  font-size: 14px;
}

.btn:hover {
  text-decoration: none;
}

.btn.primary {
  background: var(--brand);
  color: #04140e;
  font-weight: 600;
  box-shadow: 0 8px 30px rgba(46, 230, 168, 0.22);
}

.btn.primary:hover {
  background: #4df0bb;
}

.btn.ghost {
  border: 1px solid var(--border-strong);
  color: var(--text);
}

.btn.ghost:hover {
  border-color: var(--brand);
  color: var(--brand-text);
}

.course-slot {
  min-height: 96px;
  margin-top: 34px;
}

.course {
  padding: 22px 24px;
  border: 1px solid var(--border);
  border-radius: 14px;
  background: rgba(16, 19, 25, 0.82);
  backdrop-filter: blur(10px);
}

.course-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.course-place {
  margin: 0 0 4px;
  font-size: 11px;
  color: var(--brand-text);
  letter-spacing: 0.12em;
}

.course h2 {
  margin: 0;
  font-size: 18px;
}

.close {
  flex: none;
  width: 26px;
  height: 26px;
  border: 1px solid var(--border);
  border-radius: 50%;
  background: transparent;
  color: var(--text-muted);
  font-size: 14px;
  line-height: 1;
  cursor: pointer;
}

.close:hover {
  border-color: var(--brand);
  color: var(--text);
}

.course-summary {
  margin: 10px 0 14px;
  color: var(--text-muted);
  font-size: 13px;
}

.course-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin: 0;
}

.course-meta dt {
  font-size: 11px;
  color: var(--text-muted);
  letter-spacing: 0.1em;
}

.course-meta dd {
  margin: 3px 0 0;
  font-size: 13px;
}

.stack {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.stack span {
  padding: 1px 8px;
  border: 1px solid var(--border);
  border-radius: 999px;
  font-size: 11px;
  color: var(--text-muted);
}

.draft {
  margin: 12px 0 0;
  font-size: 11px;
  color: #e6b566;
}

.course-empty {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  padding: 16px 18px;
  border: 1px dashed var(--border);
  border-radius: 12px;
  color: var(--text-muted);
  font-size: 13px;
}

.course-empty b {
  color: var(--brand-text);
  font-weight: 500;
}

.pulse-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand);
  box-shadow: 0 0 10px var(--glow);
  animation: blink 2.2s ease-in-out infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.25; }
}

.hint {
  position: absolute;
  bottom: 26px;
  left: 6vw;
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  font-size: 12px;
  color: var(--text-muted);
  letter-spacing: 0.04em;
}

.panel-enter-active,
.panel-leave-active {
  transition: opacity 0.28s ease, transform 0.28s ease;
}

.panel-enter-from,
.panel-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

.block {
  padding: 24px 24px 96px;
}

.block-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 18px;
}

.block-head h2 {
  margin: 0;
  font-size: 20px;
}

.block-head a {
  font-size: 13px;
  color: var(--text-muted);
}

.project-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.project {
  padding: 22px;
  border: 1px solid var(--border);
  border-radius: 14px;
  background: var(--surface-muted);
  transition: border-color 0.2s ease, transform 0.2s ease;
}

.project:hover {
  border-color: rgba(46, 230, 168, 0.35);
  transform: translateY(-2px);
}

.project h3 {
  margin: 0 0 8px;
  font-size: 16px;
}

.project p {
  margin: 0 0 14px;
  color: var(--text-muted);
  font-size: 14px;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tags span {
  padding: 2px 10px;
  border: 1px solid var(--border);
  border-radius: 999px;
  font-size: 12px;
  color: var(--text-muted);
}

@media (max-width: 980px) {
  .hero {
    display: block;
    min-height: auto;
    padding: 24px 0 64px;
    overflow: visible;
  }

  .globe-layer {
    position: relative;
    top: 0;
    left: 0;
    width: 100%;
    height: 58vh;
    transform: none;
  }

  .hero-grid {
    display: block;
  }

  .hero-right {
    max-width: none;
    padding-top: 16px;
  }

  h1 {
    font-size: 38px;
  }

  .hint {
    position: static;
    justify-content: center;
    margin-top: 10px;
  }
}

@media (max-width: 600px) {
  h1 {
    font-size: 32px;
  }

  .globe-layer {
    height: 46vh;
  }
}
</style>
