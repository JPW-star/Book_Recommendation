<script setup>
/**
 * UserMenu — 로그인 사용자 드롭다운(WAI-ARIA menu button).
 * 항목: 내 프로필(/users/:username), 설정, 관리자(staff 만), 로그아웃.
 * Emits: logout — 실제 로그아웃 처리는 AppHeader 가 한다.
 */
import { computed, nextTick, ref, useId, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import { useClickOutside } from '@/composables/useClickOutside'
import { getRank } from '@/utils/constants'
import AppIcon from '@/components/common/AppIcon.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'

const emit = defineEmits(['logout'])

const auth = useAuthStore()
const route = useRoute()

const uid = useId()
const menuId = `user-menu-${uid}`
const buttonId = `user-menu-button-${uid}`

const root = ref(null)
const button = ref(null)
const menu = ref(null)
const open = ref(false)

const me = computed(() => auth.me)
const rank = computed(() => getRank(me.value?.rank))

const items = computed(() => [
  {
    key: 'profile',
    label: '내 프로필',
    icon: 'user',
    to: { name: 'profile', params: { username: me.value?.username } },
  },
  { key: 'settings', label: '설정', icon: 'settings', to: { name: 'settings' } },
  ...(auth.isStaff
    ? [{ key: 'admin', label: '관리자 · 신고 관리', icon: 'shield', to: { name: 'adminReports' } }]
    : []),
])

function menuItems() {
  return Array.from(menu.value?.querySelectorAll('[role="menuitem"]') ?? [])
}

async function openMenu(focus = 'first') {
  open.value = true
  await nextTick()
  const list = menuItems()
  const target = focus === 'last' ? list[list.length - 1] : list[0]
  target?.focus()
}

function closeMenu({ restoreFocus = false } = {}) {
  if (!open.value) return
  open.value = false
  if (restoreFocus) button.value?.focus()
}

function toggle() {
  if (open.value) closeMenu()
  else openMenu()
}

function onButtonKeydown(event) {
  if (event.key === 'ArrowDown' || event.key === 'Enter' || event.key === ' ') {
    event.preventDefault()
    openMenu('first')
  } else if (event.key === 'ArrowUp') {
    event.preventDefault()
    openMenu('last')
  }
}

function onMenuKeydown(event) {
  const list = menuItems()
  const index = list.indexOf(document.activeElement)
  let next = null
  if (event.key === 'ArrowDown') next = (index + 1) % list.length
  else if (event.key === 'ArrowUp') next = (index - 1 + list.length) % list.length
  else if (event.key === 'Home') next = 0
  else if (event.key === 'End') next = list.length - 1
  else if (event.key === 'Escape') {
    event.preventDefault()
    closeMenu({ restoreFocus: true })
    return
  } else if (event.key === 'Tab') {
    closeMenu()
    return
  }
  if (next !== null) {
    event.preventDefault()
    list[next]?.focus()
  }
}

function onLogout() {
  closeMenu()
  emit('logout')
}

useClickOutside(root, () => closeMenu(), { enabled: open })
watch(
  () => route.fullPath,
  () => closeMenu(),
)
</script>

<template>
  <div v-if="me" ref="root" class="user-menu">
    <button
      :id="buttonId"
      ref="button"
      type="button"
      class="user-menu__button"
      aria-haspopup="menu"
      :aria-expanded="String(open)"
      :aria-controls="menuId"
      @click="toggle"
      @keydown="onButtonKeydown"
    >
      <UserAvatar :username="me.username" :rank="me.rank" size="sm" show-rank />
      <span class="user-menu__name">{{ me.username }}</span>
      <span class="sr-only">계정 메뉴</span>
      <AppIcon
        name="chevron-down"
        class="user-menu__chevron"
        :class="{ 'is-open': open }"
        :size="16"
      />
    </button>

    <Transition name="dropdown">
      <div
        v-show="open"
        :id="menuId"
        ref="menu"
        class="user-menu__panel"
        role="menu"
        :aria-labelledby="buttonId"
        @keydown="onMenuKeydown"
      >
        <div class="user-menu__summary" role="none">
          <p class="user-menu__summary-name">{{ me.username }}</p>
          <p class="user-menu__summary-rank" :style="{ color: rank.color }">
            {{ rank.icon }} {{ rank.label }} · {{ me.reputation ?? 0 }}점
          </p>
        </div>
        <RouterLink
          v-for="item in items"
          :key="item.key"
          :to="item.to"
          class="user-menu__item"
          role="menuitem"
          tabindex="-1"
          @click="closeMenu()"
        >
          <AppIcon :name="item.icon" :size="18" />
          {{ item.label }}
        </RouterLink>
        <div class="user-menu__divider" role="separator" />
        <button
          type="button"
          class="user-menu__item user-menu__item--danger"
          role="menuitem"
          tabindex="-1"
          @click="onLogout"
        >
          <AppIcon name="logout" :size="18" />
          로그아웃
        </button>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.user-menu {
  position: relative;
}

.user-menu__button {
  display: flex;
  align-items: center;
  gap: var(--sp-2);
  min-height: 44px;
  padding: var(--sp-1) var(--sp-3) var(--sp-1) var(--sp-1);
  background: var(--warm-100);
  border-radius: var(--radius-pill);
  transition: background-color var(--dur-fast) var(--ease);
}

.user-menu__button:hover,
.user-menu__button[aria-expanded='true'] {
  background: var(--garden-100);
}

.user-menu__name {
  max-width: 120px;
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-800);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.user-menu__chevron {
  color: var(--garden-600);
  transition: transform var(--dur-fast) var(--ease);
}

.user-menu__chevron.is-open {
  transform: rotate(180deg);
}

.user-menu__panel {
  position: absolute;
  top: calc(100% + var(--sp-2));
  right: 0;
  z-index: var(--z-dropdown);
  min-width: 232px;
  padding: var(--sp-2);
  background: var(--surface);
  border: 1px solid var(--garden-100);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.user-menu__summary {
  padding: var(--sp-2) var(--sp-3) var(--sp-3);
  margin-bottom: var(--sp-1);
  border-bottom: 1px solid var(--warm-200);
}

.user-menu__summary-name {
  font-weight: 700;
  color: var(--text-strong);
}

.user-menu__summary-rank {
  font-size: var(--fs-12);
  font-weight: 600;
}

.user-menu__item {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  width: 100%;
  min-height: 40px;
  padding: 0 var(--sp-3);
  font-size: var(--fs-14);
  color: var(--garden-700);
  text-align: left;
  text-decoration: none;
  border-radius: var(--radius-sm);
}

.user-menu__item:hover,
.user-menu__item:focus-visible {
  background: var(--garden-50);
  color: var(--garden-800);
}

.user-menu__item--danger {
  color: var(--danger-strong);
}

.user-menu__item--danger:hover,
.user-menu__item--danger:focus-visible {
  background: var(--danger-soft);
  color: var(--danger-strong);
}

.user-menu__divider {
  height: 1px;
  margin: var(--sp-1) 0;
  background: var(--warm-200);
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition:
    opacity var(--dur-fast) var(--ease),
    transform var(--dur-fast) var(--ease);
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

@media (max-width: 1200px) {
  .user-menu__name {
    display: none;
  }
}
</style>
