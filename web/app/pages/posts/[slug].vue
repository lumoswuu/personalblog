<script setup lang="ts">
const route = useRoute()
const config = useRuntimeConfig()
const baseURL = import.meta.server ? config.apiBase : config.public.apiBase

const { data: post } = await useAsyncData(
  `post-${route.params.slug}`,
  () => $fetch<PostDetail>(`/posts/${route.params.slug}/`, { baseURL }),
)

if (!post.value) {
  throw createError({ statusCode: 404, statusMessage: '文章不存在', fatal: true })
}

useHead({
  title: () => (post.value ? `${post.value.title} · Lumos` : 'Lumos'),
  meta: [
    { name: 'description', content: () => post.value?.summary ?? '' },
  ],
})
</script>

<template>
  <article v-if="post" class="container page">
    <header class="head">
      <h1>{{ post.title }}</h1>
      <div class="meta">
        <time :datetime="post.published_at">{{ post.published_at.slice(0, 10) }}</time>
        <span v-for="tag in post.tags" :key="tag.slug" class="tag">{{ tag.name }}</span>
      </div>
    </header>

    <!-- 正文由后台在保存时由 Markdown 渲染，此处直接注入 -->
    <div class="content" v-html="post.content_html" />

    <NuxtLink to="/posts" class="back">← 返回列表</NuxtLink>
  </article>
</template>

<style scoped>
.page {
  padding: 48px 0 24px;
}

.head {
  padding-bottom: 20px;
  border-bottom: 1px solid var(--border);
}

h1 {
  margin: 0 0 12px;
  font-size: 30px;
  line-height: 1.3;
}

.meta {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  color: var(--text-muted);
}

.tag {
  padding: 2px 10px;
  border: 1px solid var(--border);
  border-radius: 999px;
}

.content {
  margin-top: 28px;
  font-size: 16px;
  line-height: 1.8;
}

.content :deep(h2),
.content :deep(h3) {
  margin: 32px 0 12px;
}

.content :deep(p) {
  margin: 0 0 16px;
}

.content :deep(img) {
  max-width: 100%;
  border-radius: 8px;
}

.content :deep(pre) {
  overflow-x: auto;
  padding: 16px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface-muted);
  font-size: 14px;
  line-height: 1.6;
}

.content :deep(code) {
  padding: 2px 6px;
  border-radius: 4px;
  background: var(--surface-muted);
  font-size: 14px;
}

.content :deep(pre code) {
  padding: 0;
  background: none;
}

.content :deep(table) {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.content :deep(th),
.content :deep(td) {
  padding: 8px 12px;
  border: 1px solid var(--border);
}

.back {
  display: inline-block;
  margin-top: 40px;
  font-size: 14px;
  color: var(--text-muted);
}
</style>
