<script setup lang="ts">
const { data: projectData } = await useApi<ApiPage<Project>>('/projects/', { page_size: 50 })

const projects = computed(() => projectData.value?.results ?? [])

useHead({ title: '项目 · 瞻星揽月' })
</script>

<template>
  <div class="container page">
    <p class="eyebrow">项目</p>
    <h1>做过的东西</h1>
    <p class="lead">课程作业、竞赛作品与在研项目，按时间倒序。</p>

    <ul v-if="projects.length" class="grid">
      <li v-for="project in projects" :key="project.id" class="card">
        <div class="card-head">
          <h2>{{ project.title }}</h2>
          <span v-if="project.is_featured" class="featured">推荐</span>
        </div>
        <p class="summary">{{ project.summary }}</p>
        <div class="tags">
          <span v-for="tech in project.tech_stack" :key="tech" class="tag">{{ tech }}</span>
        </div>
        <div class="links">
          <a v-if="project.demo_url" :href="project.demo_url" target="_blank" rel="noopener">在线演示 →</a>
          <a v-if="project.repo_url" :href="project.repo_url" target="_blank" rel="noopener">源码 →</a>
        </div>
      </li>
    </ul>
    <p v-else class="empty">还没有添加项目。登录 <a href="/admin/">后台</a> 添加。</p>
  </div>
</template>

<style scoped>
.page {
  padding: 64px 0 24px;
}

.eyebrow {
  margin: 0 0 10px;
  font-size: 12px;
  color: var(--brand-text);
  letter-spacing: 0.16em;
}

h1 {
  margin: 0 0 8px;
  font-size: 32px;
  letter-spacing: -0.02em;
}

.lead {
  margin: 0 0 28px;
  color: var(--text-muted);
  font-size: 14px;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.card {
  padding: 22px;
  border: 1px solid var(--border);
  border-radius: 14px;
  background: var(--surface-muted);
  transition: border-color 0.2s ease, transform 0.2s ease;
}

.card:hover {
  border-color: rgba(46, 230, 168, 0.35);
  transform: translateY(-2px);
}

.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

h2 {
  margin: 0;
  font-size: 16px;
}

.featured {
  flex: none;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--brand);
  color: #004d26;
  font-size: 12px;
}

.summary {
  margin: 8px 0 14px;
  color: var(--text-muted);
  font-size: 14px;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag {
  padding: 2px 10px;
  border: 1px solid var(--border);
  border-radius: 999px;
  font-size: 12px;
  color: var(--text-muted);
}

.links {
  display: flex;
  gap: 16px;
  margin-top: 16px;
  font-size: 13px;
}

.empty {
  color: var(--text-muted);
}
</style>
