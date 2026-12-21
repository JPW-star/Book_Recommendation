<script setup>
/** NotificationBell — 읽지 않은 알림 수 배지 + /notifications 링크. 카운트는 notifications 스토어(60초 폴링). */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import { useNotificationStore } from '@/stores/notifications'
import AppIcon from '@/components/common/AppIcon.vue'

const notifications = useNotificationStore()

const count = computed(() => notifications.unreadCount)
const badge = computed(() => (count.value > 99 ? '99+' : String(count.value)))
const label = computed(() => (count.value ? `알림, 읽지 않은 알림 ${count.value}개` : '알림'))
</script>

<template>
  <RouterLink :to="{ name: 'notifications' }" class="bell" :aria-label="label">
    <AppIcon name="bell" :size="20" />
    <span v-if="count > 0" class="bell__badge" aria-hidden="true">{{ badge }}</span>
  </RouterLink>
</template>

<style scoped>
.bell {
  position: relative;
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  color: var(--garden-700);
  background: var(--warm-100);
  border-radius: var(--radius-md);
  text-decoration: none;
  transition: background-color var(--dur-fast) var(--ease);
}

.bell:hover,
.bell.router-link-active {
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
</style>
