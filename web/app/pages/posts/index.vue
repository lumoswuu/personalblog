<script setup lang="ts">
const route = useRoute()

const categories = [
  { key: 'all', label: '全部', match: '' },
  { key: 'note', label: '技术笔记', match: '笔记' },
  { key: 'photo', label: '摄影', match: '摄影' },
  { key: 'moment', label: '动态', match: '动态' },
  { key: 'mindmap', label: '思维导图', match: '导图' },
]

const { data: postData } = await useApi<ApiPage<PostSummary>>('/posts/', { page_size: 50 })

const posts = computed(() => postData.value?.results ?? [])
const activeKey = computed(() => {
  const key = String(route.query.type || 'all')
  return categories.some(item => item.key === key) ? key : 'all'
})

const filtered = computed(() => {
  const current = categories.find(item => item.key === activeKey.value)
  if (!current || !current.match) return posts.value
  return posts.value.filter(post =>
    post.tags.some(tag => tag.name.includes(current.match as string)),
  )
})

function tagCount(match: string) {
  if (!match) return posts.value.length
  return posts.value.filter(post => post.tags.some(tag => tag.name.includes(match))).length
}

useHead({ title: '博客 · 瞻星揽月' })
</script>

<template>
  <div class="container page">
    <header class="head">
      <p class="eyebrow">博客</p>
      <h1>笔记、影像与零碎的想法</h1>
      <p class="lead">技术笔记为主，也放摄影、短动态和思维导图。</p>
    </header>

    <ul class="tabs">
      <li v-for="item in categories" :key="item.key">
        <NuxtLink
          :to="item.key === 'all' ? '/posts' : `/posts?type=${item.key}`"
          :class="{ active: activeKey === item.key }"
        >
          {{ item.label }}
          <span class="count">{{ tagCount(item.match) }}</span>
        </NuxtLink>
      </li>
    </ul>

    <ul v-if="filtered.length" class="post-list">
      <li v-for="post in filtered" :key="post.id">
        <NuxtLink :to="`/posts/${post.slug}`" class="post-item">
          <div class="post-title">{{ post.title }}</div>
          <p v-if="post.summary" class="post-summary">{{ post.summary }}</p>
          <div class="post-meta">
            <span v-for="tag in post.tags" :key="tag.slug" class="meta-tag">{{ tag.name }}</span>
            <time :datetime="post.published_at">{{ post.published_at.slice(0, 10) }}</time>
          </div>
        </NuxtLink>
      </li>
    </ul>

    <p v-else class="empty">
      这个分类下还没有内容。在后台发布文章时，给文章加上
      <b>笔记</b> / <b>摄影</b> / <b>动态</b> / <b>导图</b> 标签，就会自动归到这里。
    </p>
  </div>
</template>

<style scoped>
.page {
  padding: 64px 24px 24px;
  max-width: 860px;
}

.eyebrow {
  margin: 0 0 10px;
  font-size: 12px;
  color: var(--brand-text);
  letter-spacing: 0.16em;
}

h1 {
  margin: 0 0 12px;
  font-size: 34px;
  letter-spacing: -0.02em;
}

.lead {
  margin: 0 0 34px;
  color: var(--text-muted);
  font-size: 15px;
}

.tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 0 0 20px;
  padding: 0 0 18px;
  border-bottom: 1px solid var(--border);
  list-style: none;
}

.tabs a {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 14px;
  border: 1px solid var(--border);
  border-radius: 999px;
  font-size: 13px;
  color: var(--text-muted);
  transition: border-color 0.2s ease, color 0.2s ease;
}

.tabs a:hover,
.tabs a.active {
  border-color: rgba(46, 230, 168, 0.5);
  color: var(--brand-text);
  text-decoration: none;
}

.count {
  font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace;
  font-size: 11px;
  opacity: 0.7;
}

.post-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.post-item {
  display: block;
  padding: 22px 20px;
  border: 1px solid transparent;
  border-bottom-color: var(--border);
  color: var(--text);
  transition: background 0.2s ease, border-color 0.2s ease;
}

.post-item:hover {
  border-color: var(--border);
  border-radius: 12px;
  background: var(--surface-muted);
  text-decoration: none;
}

.post-title {
  font-size: 17px;
  font-weight: 500;
}

.post-summary {
  margin: 6px 0 0;
  color: var(--text-muted);
  font-size: 14px;
}

.post-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
  font-size: 12px;
  color: var(--text-muted);
}

.meta-tag {
  padding: 1px 8px;
  border: 1px solid var(--border);
  border-radius: 999px;
  color: var(--brand-text);
}

.post-meta time {
  font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace;
}

.empty {
  padding: 40px 0;
  color: var(--text-muted);
  font-size: 14px;
  line-height: 1.9;
}

.empty b {
  color: var(--brand-text);
  font-weight: 500;
}

@media (max-width: 600px) {
  h1 {
    font-size: 26px;
  }
}
</style>
