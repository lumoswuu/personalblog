<script setup lang="ts">
useHead({ title: '关于 · 瞻星揽月' })

const skills = [
  {
    title: '前端',
    items: ['Vue 3 / Nuxt', 'TypeScript', 'Three.js', 'OpenLayers', 'CSS 与动效'],
  },
  {
    title: '后端',
    items: ['Python / Django', 'Django REST Framework', 'PostgreSQL / PostGIS', '接口设计'],
  },
  {
    title: '数据与工程',
    items: ['空间分析', '点云处理', 'GDAL', 'Docker / Linux'],
  },
]

const timeline = [
  {
    time: '2023 — 2027',
    title: '地理信息科学 · 本科',
    desc: '系统学习 GIS 原理、遥感与空间数据库，课余自学前后端开发。',
  },
  {
    time: '2025',
    title: 'WebGIS 与点云项目',
    desc: '完成栖息地适宜性分析与山区点云处理的课程设计，负责算法与可视化。',
  },
  {
    time: '2026',
    title: '独立开发个人站',
    desc: '用 Nuxt + Django + PostGIS + Docker 搭建并部署本站，负责从设计到运维全流程。',
  },
]
</script>

<template>
  <div class="container page">
    <section class="intro">
      <p class="eyebrow">关于我</p>
      <h1>吴彦祺</h1>
      <p class="lead">
        地理信息科学专业，2027 届。<br>
        我在意两件事：空间数据能不能被正确计算，以及结果能不能被人真正用起来。
      </p>
      <p class="body">
        日常写 Python 和 TypeScript，做过空间分析、点云处理与 WebGIS 页面。
        喜欢把复杂的数据处理流程收进一个干净的界面里，也喜欢把踩过的坑写下来。
      </p>
      <div class="links">
        <a href="https://github.com/lumoswuu" target="_blank" rel="noopener">GitHub ↗</a>
      </div>
    </section>

    <section class="block">
      <h2>技术栈</h2>
      <div class="skills">
        <div v-for="group in skills" :key="group.title" class="skill">
          <h3>{{ group.title }}</h3>
          <ul>
            <li v-for="item in group.items" :key="item">{{ item }}</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="block">
      <h2>时间线</h2>
      <ol class="timeline">
        <li v-for="item in timeline" :key="item.time">
          <span class="time">{{ item.time }}</span>
          <div>
            <h3>{{ item.title }}</h3>
            <p>{{ item.desc }}</p>
          </div>
        </li>
      </ol>
    </section>
  </div>
</template>

<style scoped>
.page {
  padding: 64px 24px 24px;
  max-width: 820px;
}

.eyebrow {
  margin: 0 0 10px;
  font-size: 12px;
  color: var(--brand-text);
  letter-spacing: 0.16em;
}

h1 {
  margin: 0 0 20px;
  font-size: 44px;
  letter-spacing: -0.03em;
}

.lead {
  margin: 0 0 18px;
  font-size: 18px;
  line-height: 1.7;
}

.body {
  max-width: 640px;
  margin: 0 0 22px;
  color: var(--text-muted);
  font-size: 15px;
}

.links {
  display: flex;
  gap: 16px;
  font-size: 14px;
}

.block {
  margin-top: 56px;
}

.block h2 {
  margin: 0 0 18px;
  font-size: 20px;
}

.skills {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.skill {
  padding: 20px;
  border: 1px solid var(--border);
  border-radius: 14px;
  background: var(--surface-muted);
}

.skill h3 {
  margin: 0 0 10px;
  font-size: 14px;
  color: var(--brand-text);
  letter-spacing: 0.06em;
}

.skill ul {
  margin: 0;
  padding: 0;
  list-style: none;
}

.skill li {
  padding: 3px 0;
  color: var(--text-muted);
  font-size: 14px;
}

.timeline {
  margin: 0;
  padding: 0;
  list-style: none;
}

.timeline li {
  display: grid;
  grid-template-columns: 120px 1fr;
  gap: 20px;
  padding: 18px 0;
  border-top: 1px solid var(--border);
}

.timeline li:last-child {
  border-bottom: 1px solid var(--border);
}

.time {
  padding-top: 2px;
  font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace;
  font-size: 12px;
  color: var(--text-muted);
}

.timeline h3 {
  margin: 0 0 4px;
  font-size: 15px;
}

.timeline p {
  margin: 0;
  color: var(--text-muted);
  font-size: 14px;
}

@media (max-width: 720px) {
  .skills {
    grid-template-columns: 1fr;
  }

  .timeline li {
    grid-template-columns: 1fr;
    gap: 6px;
  }
}
</style>
