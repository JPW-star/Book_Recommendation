<script setup>
/**
 * NotificationBell — 읽지 않은 알림 수 배지 + 최근 알림 드롭다운(NotificationPanel: 최근 5개, 모두 읽음, 모든 알림 보기).
 * 카운트는 notifications 스토어(60초 폴링). 사용법은 그대로 `<NotificationBell />` (props 없음).
 * 디스클로저 패턴: 버튼 aria-expanded/aria-controls, Esc 로 닫고 버튼으로 포커스 복귀, 바깥을 누르거나 경로가 바뀌면 닫힌다.
 */
import { computed, ref, useId, watch } from 'vue'
import { useRoute } from 'vue-router'

import { useClickOutside } from '@/composables/useClickOutside'
import { useNotificationStore } from '@/stores/notifications'
import AppIcon from '@/components/common/AppIcon.vue'
import NotificationPanel from '@/components/notification/NotificationPanel.vue'

const notifications = useNotificationStore()
const route = useRoute()

const panelId = `notification-panel-${useId()}`
const root = ref(null)
const button = ref(null)
const open = ref(false)

const count = computed(() => notifications.unreadCount)
const badge = computed(() => (count.value > 99 ? '99+' : String(count.value)))
const label = computed(() => (count.value ? `알림, 읽지 않은 알림 ${count.value}개` : '알림'))

function close({ restoreFocus = false } = {}) {
  if (!open.value) return
  open.value = false
  if (restoreFocus) button.value?.focus()
}

function toggle() {
  if (open.value) close()
  else open.value = true
}

function onKeydown(event) {
  if (event.key !== 'Escape' || !open.value) return
  event.stopPropagation()
  close({ restoreFocus: true })
}

useClickOutside(root, () => close(), { enabled: open })
watch(
  () => route.fullPath,
  () => close(),
)
</script>

<template>
  <div ref="root" class="bell" @keydown="onKeydown">
    <button
      ref="button"
      type="button"
      class="bell__button"
      :class="{ 'is-open': open }"
      :aria-label="label"
      :aria-expanded="String(open)"
      :aria-controls="panelId"
      @click="toggle"
    >
      <AppIcon name="bell" :size="20" />
      <span v-if="count > 0" class="bell__badge" aria-hidden="true">{{ badge }}</span>
    </button>

    <Transition name="bell-panel">
      <NotificationPanel v-if="open" :id="panelId" class="bell__panel" @close="close()" />
    </Transition>
  </div>
</template>

<style scoped>
.bell {
  position: relative;
}

.bell__button {
  position: relative;
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  color: var(--garden-700);
  background: var(--warm-100);
  border-radius: var(--radius-md);
  transition: background-color var(--dur-fast) var(--ease);
}

.bell__button:hover,
.bell__button.is-open {
  color: var(--garden-800);
  background: var(--garden-100);
}

.bell__badge {
  position: absolute;
  top: 4px;
  right: 2px;
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  font-size: 11px;
  font-weight: 700;
  line-height: 18px;
  text-align: center;
  color: var(--text-inverse);
  background: var(--danger);
  border: 2px solid var(--surface);
  border-radius: var(--radius-pill);
  box-sizing: content-box;
}

.bell__panel {
  position: absolute;
  top: calc(100% + var(--sp-2));
  right: 0;
  z-index: var(--z-dropdown);
}

.bell-panel-enter-active,
.bell-panel-leave-active {
  transition:
    opacity var(--dur-fast) var(--ease),
    transform var(--dur-fast) var(--ease);
}

.bell-panel-enter-from,
.bell-panel-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

@media (max-width: 480px) {
  .bell__panel {
    position: fixed;
    top: calc(var(--header-h) - var(--sp-1));
    right: var(--sp-2);
    left: var(--sp-2);
  }
}
</style>
