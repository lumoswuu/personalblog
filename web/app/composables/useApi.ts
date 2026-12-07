export type ApiPage<T> = {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export type Tag = {
  name: string
  slug: string
}

export type PostSummary = {
  id: number
  title: string
  slug: string
  summary: string
  cover_url: string
  tags: Tag[]
  published_at: string
}

export type PostDetail = PostSummary & {
  content: string
  content_html: string
  updated_at: string
}

export type Project = {
  id: number
  title: string
  slug: string
  summary: string
  description: string
  tech_stack: string[]
  repo_url: string
  demo_url: string
  cover_url: string
  location: { lng: number, lat: number } | null
  is_featured: boolean
}

/**
 * 服务端渲染时直连容器内的 api 服务，浏览器端走 Nginx 的 /api 反代。
 * 这样同一份代码在 SSR 与客户端都能拿到数据。
 */
export function useApi<T>(path: string, query: Record<string, string | number> = {}) {
  const config = useRuntimeConfig()
  const baseURL = import.meta.server ? config.apiBase : config.public.apiBase

  return useFetch<T>(path, {
    baseURL,
    query,
  })
}
