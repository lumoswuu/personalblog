<script setup lang="ts">
const { data: postData } = await useApi<ApiPage<PostSummary>>('/posts/', { page_size: 5 })
const { data: projectData } = await useApi<ApiPage<Project>>('/projects/', { featured: 1 })

const posts = computed(() => postData.value?.results ?? [])
const projects = computed(() => projectData.value?.results ?? [])
</script>

<template>
  <div class="container">
    <section class="hero">
      <p class="eyebrow">地理信息科学 · 2027 届</p>
      <h1>用代码处理空间数据，<br>也记录过程。</h1>
      <p class="lead">
        这里存放我的项目、课程笔记与踩坑记录。技术栈以 Vue 3 / Django / PostgreSQL 为主，
        空间分析部分用 PostGIS 与 OpenLayers 完成。
      </p>
    </section>

    <section v-if="projects.length" class="block">
      <div class="block-head">
        <h2>项目</h2>
        <NuxtLink to="/projects">全部 →</NuxtLink>
      </div>
      <ul class="project-list">
        <li v-for="project in projects" :key="project.id" class="project">
          <h3>{{ project.title }}</h3>
          <p>{{ project.summary }}</p>
          <div class="tags">
            <span v-for="tech in project.tech_stack" :key="tech" class="tag">{{ tech }}</span>
          </div>
        </li>
      </ul>
    </section>

    <section class="block">
      <div class="block-head">
        <h2>最近文章</h2>
        <NuxtLink to="/posts">归档 →</NuxtLink>
      </div>
      <ul v-if="posts.length" class="post-list">
        <li v-for="post in posts" :key="post.id">
          <NuxtLink :to="`/posts/${post.slug}`" class="post-item">
            <span class="post-title">{{ post.title }}</span>
            <time :datetime="post.published_at">{{ post.published_at.slice(0, 10) }}</time>
          </NuxtLink>
        </li>
      </ul>
      <p v-else class="empty">还没有发布文章。登录 <a href="/admin/">后台</a> 写第一篇。</p>
    </section>
  </div>
</template>

<style scoped>
.hero {
  padding: 64px 0 40px;
}

.eyebrow {
  margin: 0 0 12px;
  font-size: 13px;
  color: var(--text-muted);
  letter-spacing: 0.08em;
}

h1 {
  margin: 0 0 20px;
  font-size: 40px;
  line-height: 1.25;
  letter-spacing: -0.02em;
}

.lead {
  max-width: 620px;
  margin: 0;
  color: var(--text-muted);
  font-size: 15px;
}

.block {
  margin-top: 48px;
}

.block-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin-bottom: 16px;
}

h2 {
  margin: 0;
  font-size: 20px;
}

.block-head a {
  font-size: 14px;
  color: var(--text-muted);
}

.project-list,
.post-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.project {
  padding: 20px;
  border: 1px solid var(--border);
  border-radius: 12px;
  background: var(--surface-muted);
}

.project + .project {
  margin-top: 12px;
}

.project h3 {
  margin: 0 0 6px;
  font-size: 16px;
}

.project p {
  margin: 0 0 12px;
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

.post-item {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 16px;
  padding: 14px 0;
  border-bottom: 1px solid var(--border);
  color: var(--text);
}

.post-item:hover {
  text-decoration: none;
  color: var(--brand-text);
}

.post-title {
  font-size: 15px;
}

.post-item time {
  flex: none;
  color: var(--text-muted);
  font-size: 13px;
}

.empty {
  color: var(--text-muted);
  font-size: 14px;
}

@media (max-width: 600px) {
  h1 {
    font-size: 30px;
  }
}
</style>
