<script setup>
/**
 * MobileNav — 1024px 이하에서 쓰는 드로어 메뉴(BaseModal variant=drawer: 포커스 트랩·Esc·포커스 복원 포함).
 * 검색, 주요 메뉴, 계정 메뉴(로그인 시) 또는 로그인/회원가입을 담는다. 경로가 바뀌면 자동으로 닫힌다.
 *
 * v-model: 열림 여부
 * Emits: logout
 */
import { computed, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'
import { getRank } from '@/utils/constants'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import HeaderSearch from './HeaderSearch.vue'
import { NAV_LINKS } from './navLinks'

const open = defineModel({ type: Boolean, default: false })
const emit = defineEmits(['logout'])

const auth = useAuthStore()
const notifications = useNotificationStore()
const route = useRoute()

const me = computed(() => auth.me)
const rank = computed(() => getRank(me.value?.rank))
const signinTo = computed(() => ({
  name: 'signin',
  query:
    route.name && route.name !== 'signin' && route.name !== 'signup'
      ? { redirect: route.fullPath }
      : {},
}))

watch(
  () => route.fullPath,
  () => (open.value = false),
)

function onLogout() {
  open.value = false
  emit('logout')
}
</script>

<template>
  <BaseModal v-model="open" variant="drawer" aria-label="전체 메뉴" title="메뉴">
    <div class="mobile-nav">
      <HeaderSearch @navigate="open = false" />

      <nav aria-label="주요 메뉴">
        <ul class="mobile-nav__list list-reset">
          <li v-for="link in NAV_LINKS" :key="link.label">
            <RouterLink
              :to="link.to"
              class="mobile-nav__link"
              :class="{ 'is-active': link.match(route.path) }"
            >
              <AppIcon :name="link.icon" :size="20" />
              {{ link.label }}
            </RouterLink>
          </li>
        </ul>
      </nav>

      <div class="mobile-nav__account">
        <template v-if="auth.isLoggedIn && me">
          <div class="mobile-nav__me">
            <UserAvatar :username="me.username" :rank="me.rank" size="md" show-rank />
            <div>
              <p class="mobile-nav__me-name">{{ me.username }}</p>
              <p class="mobile-nav__me-rank" :style="{ color: rank.color }">
                {{ rank.icon }} {{ rank.label }} · {{ me.reputation ?? 0 }}점
              </p>
            </div>
          </div>
          <ul class="mobile-nav__list list-reset">
            <li>
              <RouterLink
                :to="{ name: 'profile', params: { username: me.username } }"
                class="mobile-nav__link"
              >
                <AppIcon name="user" :size="20" /> 내 프로필
              </RouterLink>
            </li>
            <li>
              <RouterLink :to="{ name: 'notifications' }" class="mobile-nav__link">
                <AppIcon name="bell" :size="20" /> 알림
                <span v-if="notifications.unreadCount" class="mobile-nav__count">
                  {{ notifications.unreadCount }}<span class="sr-only">개 읽지 않음</span>
                </span>
              </RouterLink>
            </li>
            <li>
              <RouterLink :to="{ name: 'settings' }" class="mobile-nav__link">
                <AppIcon name="settings" :size="20" /> 설정
              </RouterLink>
            </li>
            <li v-if="auth.isStaff">
              <RouterLink :to="{ name: 'adminReports' }" class="mobile-nav__link">
                <AppIcon name="shield" :size="20" /> 관리자 · 신고 관리
              </RouterLink>
            </li>
            <li>
              <button
                type="button"
                class="mobile-nav__link mobile-nav__link--danger"
                @click="onLogout"
              >
                <AppIcon name="logout" :size="20" /> 로그아웃
              </button>
            </li>
          </ul>
        </template>
        <div v-else class="mobile-nav__auth">
          <BaseButton variant="secondary" block :to="signinTo">로그인</BaseButton>
          <BaseButton block :to="{ name: 'signup' }">회원가입</BaseButton>
        </div>
      </div>
    </div>
  </BaseModal>
</template>

<style scoped>
.mobile-nav {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.mobile-nav__list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-1);
}

.mobile-nav__link {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  width: 100%;
  min-height: 48px;
  padding: 0 var(--sp-3);
  font-size: var(--fs-16);
  font-weight: 500;
  color: var(--garden-700);
  text-decoration: none;
  border-radius: var(--radius-md);
}

.mobile-nav__link:hover {
  background: var(--garden-50);
  color: var(--garden-800);
}

.mobile-nav__link.is-active {
  background: var(--garden-100);
  color: var(--garden-800);
  font-weight: 700;
}

.mobile-nav__link--danger {
  color: var(--danger-strong);
}

.mobile-nav__link--danger:hover {
  background: var(--danger-soft);
  color: var(--danger-strong);
}

.mobile-nav__count {
  margin-left: auto;
  min-width: 22px;
  padding: 0 6px;
  font-size: var(--fs-12);
  font-weight: 700;
  line-height: 22px;
  text-align: center;
  color: var(--text-inverse);
  background: var(--danger);
  border-radius: var(--radius-pill);
}

.mobile-nav__account {
  padding-top: var(--sp-5);
  border-top: 1px solid var(--warm-200);
}

.mobile-nav__me {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  margin-bottom: var(--sp-3);
  padding: 0 var(--sp-2);
}

.mobile-nav__me-name {
  font-weight: 700;
  color: var(--text-strong);
}

.mobile-nav__me-rank {
  font-size: var(--fs-12);
  font-weight: 600;
}

.mobile-nav__auth {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
}
</style>
