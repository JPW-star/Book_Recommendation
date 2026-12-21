<script setup>
/**
 * NotificationPanel — 알림 벨 드롭다운의 내용(최근 5개, 모두 읽음, '모든 알림 보기').
 * 열릴 때마다 마운트되어 최근 알림을 새로 불러오고, 패널로 포커스를 옮긴다.
 *
 * Props: id (aria-controls 대상)
 * Emits: close — 알림이나 '모든 알림 보기'를 눌렀을 때(이동은 링크가 한다)
 */
import { computed, onMounted, ref, useId } from 'vue'
import { RouterLink } from 'vue-router'

import { listNotifications } from '@/api/notifications'
import { useAsync } from '@/composables/useAsync'
import { useToast } from '@/composables/useToast'
import { useNotificationStore } from '@/stores/notifications'
import AppIcon from '@/components/common/AppIcon.vue'
import Spinner from '@/components/common/Spinner.vue'
import NotificationItem from './NotificationItem.vue'

defineProps({
  id: { type: String, required: true },
})

const emit = defineEmits(['close'])

const RECENT_LIMIT = 5

const store = useNotificationStore()
const toast = useToast()
const titleId = `notification-panel-title-${useId()}`
const panel = ref(null)

const recent = useAsync(
  () => listNotifications({ page_size: RECENT_LIMIT }).then((d) => d?.results ?? []),
  { initialData: [], immediate: true },
)
const items = computed(() => (recent.data.value ?? []).slice(0, RECENT_LIMIT))
const hasUnread = computed(() => store.unreadCount > 0 || items.value.some((n) => !n.is_read))

onMounted(() => {
  store.fetchUnreadCount()
  panel.value?.focus({ preventScroll: true })
})

function patchItems(predicate) {
  recent.data.value = items.value.map((n) => (predicate(n) ? { ...n, is_read: true } : n))
}

async function onActivate(notification) {
  emit('close')
  if (notification.is_read) return
  try {
    await store.markRead(notification.id, { wasUnread: true })
  } catch {
    // 다음에 열면 서버 상태대로 다시 보인다.
  }
}

const markingAll = ref(false)
async function markAll() {
  markingAll.value = true
  try {
    await store.markAllRead()
    patchItems(() => true)
  } catch (error) {
    toast.error(error)
  } finally {
    markingAll.value = false
  }
}
</script>

<template>
  <section :id="id" ref="panel" class="panel" :aria-labelledby="titleId" tabindex="-1">
    <header class="panel__header">
      <h2 :id="titleId" class="panel__title">알림</h2>
      <button
        v-if="hasUnread"
        type="button"
        class="panel__text-button"
        :disabled="markingAll"
        @click="markAll"
      >
        모두 읽음
      </button>
    </header>

    <div class="panel__body" :aria-busy="recent.loading.value ? 'true' : 'false'">
      <Spinner v-if="recent.loading.value && !items.length" centered size="sm" />
      <div v-else-if="recent.error.value" class="panel__state" role="alert">
        <p>{{ recent.error.value.message }}</p>
        <button type="button" class="panel__text-button" @click="recent.execute()">
          다시 시도
        </button>
      </div>
      <p v-else-if="!items.length" class="panel__state">
        <span class="panel__state-icon" aria-hidden="true">🍃</span>
        새 알림이 없어요
      </p>
      <ul v-else class="panel__list list-reset">
        <li v-for="item in items" :key="item.id">
          <NotificationItem :notification="item" compact @activate="onActivate" />
        </li>
      </ul>
    </div>

    <RouterLink :to="{ name: 'notifications' }" class="panel__footer" @click="emit('close')">
      모든 알림 보기
      <AppIcon name="arrow-right" :size="16" />
    </RouterLink>
  </section>
</template>

<style scoped>
.panel {
  display: flex;
  flex-direction: column;
  width: 380px;
  max-width: calc(100vw - var(--sp-8));
  max-height: min(520px, calc(100dvh - var(--header-h) - var(--sp-6)));
  background: var(--surface);
  border: 1px solid var(--garden-100);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  overflow: hidden;
}

.panel__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--sp-3) var(--sp-4);
  border-bottom: 1px solid var(--warm-200);
}

.panel__title {
  font-size: var(--fs-16);
  font-weight: 700;
  color: var(--text-strong);
}

.panel__text-button {
  min-height: 32px;
  padding: 0 var(--sp-2);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-600);
  border-radius: var(--radius-sm);
}

.panel__text-button:hover:not(:disabled) {
  background: var(--garden-50);
}

.panel__body {
  flex: 1;
  overflow-y: auto;
  overscroll-behavior: contain;
}

.panel__list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-1);
  padding: var(--sp-2);
}

.panel__state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-2);
  padding: var(--sp-8) var(--sp-4);
  font-size: var(--fs-14);
  color: var(--text-muted);
  text-align: center;
}

.panel__state-icon {
  font-size: var(--fs-24);
}

.panel__footer {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--sp-1);
  min-height: 48px;
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-700);
  text-decoration: none;
  border-top: 1px solid var(--warm-200);
}

.panel__footer:hover {
  color: var(--garden-800);
  background: var(--garden-50);
}

@media (max-width: 480px) {
  .panel {
    width: auto;
    max-width: none;
  }
}
</style>
