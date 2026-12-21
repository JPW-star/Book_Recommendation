<script setup>
/** AppFooter — 브랜드·주요 링크·저작권. */
import { RouterLink } from 'vue-router'

import AppLogo from './AppLogo.vue'
import { NAV_LINKS } from './navLinks'

const year = new Date().getFullYear()
</script>

<template>
  <footer class="app-footer">
    <div class="app-footer__inner">
      <div class="app-footer__brand">
        <RouterLink :to="{ name: 'home' }" class="app-footer__logo" aria-label="Book the Garden 홈">
          <AppLogo :subtitle="false" />
        </RouterLink>
        <p class="app-footer__tagline">한 권의 책, 하나의 기록이 정원을 키웁니다.</p>
      </div>
      <nav class="app-footer__nav" aria-label="바닥글 메뉴">
        <ul class="list-reset">
          <li v-for="link in NAV_LINKS" :key="link.label">
            <RouterLink :to="link.to" class="app-footer__link">{{ link.label }}</RouterLink>
          </li>
        </ul>
      </nav>
    </div>
    <p class="app-footer__copy">&copy; 2025–{{ year }} 준수정원. All rights reserved.</p>
  </footer>
</template>

<style scoped>
.app-footer {
  margin-top: auto;
  padding: var(--sp-10) var(--sp-6) var(--sp-8);
  background: var(--surface);
  border-top: 1px solid var(--border);
}

.app-footer__inner {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--sp-6);
  max-width: var(--container);
  margin: 0 auto;
}

.app-footer__brand {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
}

.app-footer__logo {
  display: inline-flex;
  width: fit-content;
  text-decoration: none;
  border-radius: var(--radius-sm);
}

.app-footer__tagline {
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.app-footer__nav ul {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-1) var(--sp-5);
}

.app-footer__link {
  font-size: var(--fs-14);
  font-weight: 500;
  color: var(--text);
  text-decoration: none;
}

.app-footer__link:hover {
  color: var(--garden-800);
  text-decoration: underline;
}

.app-footer__copy {
  max-width: var(--container);
  margin: var(--sp-8) auto 0;
  padding-top: var(--sp-5);
  border-top: 1px solid var(--warm-200);
  font-size: var(--fs-12);
  color: var(--text-muted);
}

@media (max-width: 768px) {
  .app-footer {
    padding: var(--sp-8) var(--sp-4) var(--sp-6);
  }
}
</style>
