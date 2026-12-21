<script setup>
/**
 * AppHeader — 고정 헤더: 로고, 주요 메뉴(홈/도서 둘러보기/커뮤니티/AI 추천/랭킹), 도서 검색(자동완성),
 * 알림 벨 + 사용자 메뉴(로그인) 또는 로그인/회원가입, 1024px 이하에서는 햄버거 → MobileNav 드로어.
 * 로그아웃 처리(토스트 + requiresAuth 페이지면 홈으로)도 여기서 한다.
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import { useToast } from '@/composables/useToast'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import AppLogo from './AppLogo.vue'
import HeaderSearch from './HeaderSearch.vue'
import MobileNav from './MobileNav.vue'
import NotificationBell from './NotificationBell.vue'
import UserMenu from './UserMenu.vue'
import { NAV_LINKS } from './navLinks'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const toast = useToast()

const scrolled = ref(false)
const mobileOpen = ref(false)

const signinTo = computed(() => ({
  name: 'signin',
  query:
    route.name && !['signin', 'signup', 'notFound'].includes(route.name)
      ? { redirect: route.fullPath }
      : {},
}))

function onScroll() {
  scrolled.value = window.scrollY > 8
}

async function logout() {
  await auth.logout()
  toast.success('로그아웃했어요. 또 만나요!')
  if (route.meta.requiresAuth) router.push({ name: 'home' })
}

onMounted(() => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
})
onBeforeUnmount(() => window.removeEventListener('scroll', onScroll))
</script>

<template>
  <header class="app-header" :class="{ 'is-scrolled': scrolled }">
    <div class="app-header__inner">
      <RouterLink :to="{ name: 'home' }" class="app-header__logo" aria-label="Book the Garden 홈">
        <AppLogo />
      </RouterLink>

      <nav class="app-header__nav" aria-label="주요 메뉴">
        <ul class="app-header__nav-list list-reset">
          <li v-for="link in NAV_LINKS" :key="link.label">
            <RouterLink
              :to="link.to"
              class="app-header__nav-link"
              :class="{ 'is-active': link.match(route.path) }"
            >
              <AppIcon v-if="link.icon === 'sparkles'" name="sparkles" :size="16" />
              {{ link.label }}
            </RouterLink>
          </li>
        </ul>
      </nav>

      <HeaderSearch class="app-header__search" />

      <div class="app-header__actions">
        <template v-if="auth.isLoggedIn">
          <NotificationBell />
          <UserMenu class="app-header__user" @logout="logout" />
        </template>
        <template v-else-if="auth.ready">
          <BaseButton class="app-header__auth" variant="ghost" size="sm" :to="signinTo">
            로그인
          </BaseButton>
          <BaseButton class="app-header__auth" size="sm" :to="{ name: 'signup' }">
            회원가입
          </BaseButton>
        </template>

        <BaseButton
          class="app-header__menu-button"
          variant="ghost"
          icon-only
          aria-label="전체 메뉴 열기"
          aria-haspopup="dialog"
          :aria-expanded="String(mobileOpen)"
          @click="mobileOpen = true"
        >
          <AppIcon name="menu" :size="22" />
        </BaseButton>
      </div>
    </div>

    <MobileNav v-model="mobileOpen" @logout="logout" />
  </header>
</template>

<style scoped>
.app-header {
  position: fixed;
  inset: 0 0 auto;
  z-index: var(--z-header);
  height: var(--header-h);
  background: var(--header-bg);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid transparent;
  transition:
    background-color var(--dur) var(--ease),
    border-color var(--dur) var(--ease),
    box-shadow var(--dur) var(--ease);
}

.app-header.is-scrolled {
  background: var(--surface);
  border-bottom-color: var(--warm-200);
  box-shadow: var(--shadow-xs);
}

html.is-scroll-locked .app-header {
  padding-right: var(--scrollbar-gap, 0);
}

.app-header__inner {
  display: flex;
  align-items: center;
  gap: var(--sp-6);
  max-width: 1440px;
  height: 100%;
  margin: 0 auto;
  padding: 0 var(--sp-8);
}

.app-header__logo {
  flex-shrink: 0;
  display: inline-flex;
  text-decoration: none;
  border-radius: var(--radius-sm);
}

.app-header__nav-list {
  display: flex;
  align-items: center;
  gap: var(--sp-1);
}

.app-header__nav-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 40px;
  padding: 0 var(--sp-3);
  font-size: var(--fs-14);
  font-weight: 500;
  color: var(--garden-700);
  text-decoration: none;
  white-space: nowrap;
  border-radius: var(--radius-sm);
  transition:
    background-color var(--dur-fast) var(--ease),
    color var(--dur-fast) var(--ease);
}

.app-header__nav-link:hover {
  background: var(--garden-50);
  color: var(--garden-800);
}

.app-header__nav-link.is-active {
  background: var(--garden-100);
  color: var(--garden-800);
  font-weight: 700;
}

.app-header__search {
  flex: 1;
  min-width: 160px;
  max-width: 380px;
  margin-left: auto;
}

.app-header__actions {
  display: flex;
  align-items: center;
  gap: var(--sp-2);
  flex-shrink: 0;
}

.app-header__menu-button {
  display: none;
}

@media (max-width: 1200px) {
  .app-header__inner {
    gap: var(--sp-4);
    padding: 0 var(--sp-6);
  }

  .app-header__logo :deep(.logo__subtitle) {
    display: none;
  }
}

@media (max-width: 1024px) {
  .app-header__nav {
    display: none;
  }

  .app-header__menu-button {
    display: inline-flex;
  }
}

@media (max-width: 768px) {
  .app-header__inner {
    padding: 0 var(--sp-4);
    gap: var(--sp-2);
  }

  .app-header__search,
  .app-header__auth,
  .app-header__user {
    display: none;
  }

  .app-header__actions {
    margin-left: auto;
  }
}

@media (max-width: 480px) {
  .app-header__logo :deep(.logo__text) {
    display: none;
  }
}
</style>
