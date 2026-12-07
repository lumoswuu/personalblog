<script setup lang="ts">
const { siteName } = useAppConfig()
</script>

<template>
  <div class="shell">
    <header class="nav">
      <div class="container nav-inner">
        <NuxtLink to="/" class="brand">{{ siteName }}</NuxtLink>
        <nav class="nav-links">
          <NuxtLink to="/posts">文章</NuxtLink>
          <NuxtLink to="/projects">项目</NuxtLink>
          <a href="/admin/" target="_blank" rel="noopener">后台</a>
        </nav>
      </div>
    </header>

    <main>
      <NuxtPage />
    </main>

    <footer class="footer">
      <div class="container">
        <span>© {{ new Date().getFullYear() }} Lumos · 地理信息科学与软件开发</span>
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
  position: sticky;
  top: 0;
  z-index: 10;
  border-bottom: 1px solid var(--border);
  background: var(--surface);
}

.nav-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
}

.brand {
  font-size: 18px;
  font-weight: 600;
  color: var(--text);
  letter-spacing: 0.04em;
}

.nav-links {
  display: flex;
  gap: 20px;
  font-size: 14px;
}

.nav-links a {
  color: var(--text-muted);
}

.nav-links a:hover,
.nav-links a.router-link-active {
  color: var(--text);
  text-decoration: none;
}

main {
  flex: 1;
}

.footer {
  margin-top: 64px;
  padding: 24px 0;
  border-top: 1px solid var(--border);
  color: var(--text-muted);
  font-size: 13px;
}
</style>
