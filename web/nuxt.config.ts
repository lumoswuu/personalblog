// https://nuxt.com/docs/4.x/features/configuration

export default defineNuxtConfig({
  compatibilityDate: '2026-12-01',

  devtools: { enabled: false },

  ssr: true,

  app: {
    head: {
      htmlAttrs: { lang: 'zh-CN' },
      title: '吴彦祺 · Lumos',
      meta: [
        { charset: 'utf-8' },
        { name: 'viewport', content: 'width=device-width, initial-scale=1' },
        {
          name: 'description',
          content: '地理信息科学专业 · 全栈与 WebGIS 开发',
        },
        { name: 'theme-color', content: '#0FDC78' },
      ],
      link: [
        { rel: 'icon', type: 'image/svg+xml', href: '/favicon.svg' },
      ],
    },
  },

  runtimeConfig: {
    // 服务端调用时用的 API 地址（容器内直连）
    apiBase: process.env.NUXT_API_BASE || 'http://127.0.0.1:8000/api',
    public: {
      // 浏览器里用的 API 前缀，经 Nginx 反代
      apiBase: process.env.NUXT_PUBLIC_API_BASE || '/api',
    },
  },

  css: ['~/assets/css/main.css'],

  appConfig: {
    siteName: 'Lumos',
    siteDesc: '地理信息 × 软件开发',
  },
})
