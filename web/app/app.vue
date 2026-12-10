<script setup lang="ts">
const { siteName } = useAppConfig()
const route = useRoute()
</script>

<template>
  <div class="shell">
    <header class="nav">
      <div class="container nav-inner">
        <NuxtLink to="/" class="brand">
          <span class="dot" />
          {{ siteName }}
        </NuxtLink>

        <nav class="nav-links">
          <NuxtLink to="/" :class="{ active: route.path === '/' }">首页</NuxtLink>
          <NuxtLink to="/about" :class="{ active: route.path === '/about' }">关于</NuxtLink>
          <NuxtLink to="/posts" :class="{ active: route.path.startsWith('/posts') }">博客</NuxtLink>
          <NuxtLink to="/projects" :class="{ active: route.path.startsWith('/projects') }">项目</NuxtLink>
        </nav>

        <a class="admin" href="/admin/" target="_blank" rel="noopener">后台</a>
      </div>
    </header>

    <main>
      <NuxtPage />
    </main>

    <footer class="footer">
      <div class="container footer-inner">
        <span>© {{ new Date().getFullYear() }} 瞻星揽月 · 吴彦祺</span>
        <span class="beian">
          <a href="https://beian.miit.gov.cn/" target="_blank" rel="noopener">闽ICP备2026008929号-1</a>
          <a href="https://beian.mps.gov.cn/" target="_blank" rel="noopener">闽公安网备35021102002517号</a>
        </span>
        <span class="mono">lumoswu.xyz</span>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.shell {
  display: flex;
  min-height: 100vh;
  flex-direction: column;
}

.nav {
  position: fixed;
  top: 0;
  right: 0;
  left: 0;
  z-index: 50;
  border-bottom: 1px solid var(--border);
  background: rgba(7, 8, 11, 0.72);
  backdrop-filter: blur(14px);
}

.nav-inner {
  display: flex;
  align-items: center;
  gap: 24px;
  height: 62px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  font-size: 16px;
  font-weight: 600;
  color: var(--text);
  letter-spacing: 0.06em;
}

.brand:hover {
  text-decoration: none;
}

.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--brand);
  box-shadow: 0 0 12px var(--glow);
}

.nav-links {
  display: flex;
  gap: 28px;
  margin-left: auto;
  font-size: 14px;
}

.nav-links a {
  position: relative;
  padding: 4px 0;
  color: var(--text-muted);
}

.nav-links a:hover,
.nav-links a.active {
  color: var(--text);
  text-decoration: none;
}

.nav-links a.active::after {
  position: absolute;
  right: 0;
  bottom: -3px;
  left: 0;
  height: 1px;
  background: var(--brand);
  box-shadow: 0 0 8px var(--glow);
  content: '';
}

.admin {
  padding: 5px 14px;
  border: 1px solid var(--border-strong);
  border-radius: 999px;
  font-size: 13px;
  color: var(--text-muted);
}

.admin:hover {
  border-color: var(--brand);
  color: var(--brand-text);
  text-decoration: none;
}

main {
  flex: 1;
  padding-top: 62px;
}

.footer {
  margin-top: 96px;
  padding: 26px 0;
  border-top: 1px solid var(--border);
  color: var(--text-muted);
  font-size: 13px;
}

.footer-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.beian {
  display: flex;
  gap: 16px;
  font-size: 12px;
}

.beian a {
  color: var(--text-muted);
}

.beian a:hover {
  color: var(--brand-text);
  text-decoration: none;
}

.mono {
  font-family: 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace;
  font-size: 12px;
  letter-spacing: 0.08em;
}

@media (max-width: 700px) {
  .nav-inner {
    gap: 14px;
  }

  .nav-links {
    gap: 16px;
    font-size: 13px;
  }

  .admin {
    display: none;
  }

  .footer-inner {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }
}
</style>
