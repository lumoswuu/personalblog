<script setup lang="ts">
const route = useRoute()
const config = useRuntimeConfig()
const baseURL = import.meta.server ? config.apiBase : config.public.apiBase

const activeTag = computed(() => (route.query.tag ? String(route.query.tag) : ''))

const { data: postData } = await useAsyncData(
  'posts-list',
  () => $fetch<ApiPage<PostSummary>>('/posts/', {
    baseURL,
    query: { page_size: 20, ...(activeTag.value ? { tag: activeTag.value } : {}) },
  }),
  { watch: [activeTag] },
)

const { data: tagData } = await useAsyncData('tags', () =>
  $fetch<Tag[]>('/tags/', { baseURL }),
)

const posts = computed(() => postData.value?.results ?? [])
const tags = computed(() => tagData.value ?? [])

useHead({ title: '文章 · Lumos' })
</script>

<template>
  <div class="container page">
    <h1>文章</h1>

    <ul class="tag-filter">
      <li>
        <NuxtLink to="/posts" :class="{ active: !activeTag }">全部</NuxtLink>
      </li>
      <li v-for="tag in tags" :key="tag.slug">
        <NuxtLink :to="`/posts?tag=${tag.slug}`" :class="{ active: activeTag === tag.slug }">
          {{ tag.name }}
        </NuxtLink>
      </li>
    </ul>

    <ul v-if="posts.length" class="post-list">
      <li v-for="post in posts" :key="post.id">
        <NuxtLink :to="`/posts/${post.slug}`" class="post-item">
          <div class="post-title">{{ post.title }}</div>
          <div class="post-meta">
            <span v-for="tag in post.tags" :key="tag.slug" class="meta-tag">{{ tag.name }}</span>
            <time :datetime="post.published_at">{{ post.published_at.slice(0, 10) }}</time>
          </div>
        </NuxtLink>
      </li>
    </ul>
    <p v-else class="empty">暂无文章。</p>
  </div>
</template>

<style scoped>
.page {
  padding: 48px 0 24px;
}

h1 {
  margin: 0 0 24px;
  font-size: 28px;
}

.tag-filter {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 0 0 24px;
  padding: 0;
  list-style: none;
}

.tag-filter a {
  display: inline-block;
  padding: 4px 12px;
  border: 1px solid var(--border);
  border-radius: 999px;
  font-size: 13px;
  color: var(--text-muted);
}

.tag-filter a:hover,
.tag-filter a.active {
  border-color: var(--brand);
  color: var(--brand-text);
  text-decoration: none;
}

.post-list {
  margin: 0;
  padding: 0;
  list-style: none;
}

.post-item {
  display: block;
  padding: 20px 0;
  border-bottom: 1px solid var(--border);
  color: var(--text);
}

.post-item:hover {
  text-decoration: none;
  color: var(--brand-text);
}

.post-title {
  font-size: 17px;
  font-weight: 500;
}

.post-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 6px;
  font-size: 13px;
  color: var(--text-muted);
}

.meta-tag {
  color: var(--brand-text);
}

.empty {
  color: var(--text-muted);
}
</style>
