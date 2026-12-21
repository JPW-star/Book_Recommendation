<script setup>
/**
 * NotificationItem — 알림 한 줄. 이동할 곳이 있으면 링크, 없으면 버튼(눌러서 읽음 처리)으로 그린다.
 * 보낸 사람 아바타(없으면 타입 아이콘), 서버 message, 상대 시간, 읽지 않음 표시.
 *
 * Props
 * - notification (필수): Notification {id, type, actor, thread, payload, message, is_read, created_at}
 * - compact: 드롭다운용 작은 크기(스레드 제목 생략)
 * Emits: activate(notification) — 눌렀을 때(읽음 처리는 부모가 한다)
 */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import { formatDate, formatRelative } from '@/utils/format'
import UserAvatar from '@/components/common/UserAvatar.vue'
import {
  getNotificationMessage,
  getNotificationMeta,
  getNotificationTarget,
} from './notificationMeta'

const props = defineProps({
  notification: { type: Object, required: true },
  compact: { type: Boolean, default: false },
})

const emit = defineEmits(['activate'])

const auth = useAuthStore()

const n = computed(() => props.notification)
const target = computed(() => getNotificationTarget(n.value, auth.username))
const meta = computed(() => getNotificationMeta(n.value.type))
const message = computed(() => getNotificationMessage(n.value))
const unread = computed(() => !n.value.is_read)
const showThreadTitle = computed(
  () => !props.compact && n.value.thread?.title && n.value.type !== 'CONTENT_HIDDEN',
)
</script>

<template>
  <component
    :is="target ? RouterLink : 'button'"
    :to="target || undefined"
    :type="target ? undefined : 'button'"
    class="noti"
    :class="{ 'is-unread': unread, 'noti--compact': compact }"
    @click="emit('activate', notification)"
  >
    <span class="noti__visual">
      <UserAvatar
        v-if="n.actor"
        :username="n.actor.username"
        :rank="n.actor.rank"
        :size="compact ? 'sm' : 'md'"
        show-rank
      />
      <span v-else class="noti__type-icon" aria-hidden="true">{{ meta.icon }}</span>
      <span v-if="n.actor" class="noti__type-badge" aria-hidden="true">{{ meta.icon }}</span>
    </span>

    <span class="noti__body">
      <span class="sr-only">{{ unread ? '읽지 않은 ' : '' }}{{ meta.label }} 알림: </span>
      <span class="noti__message">{{ message }}</span>
      <span class="noti__meta">
        <time :datetime="n.created_at" :title="formatDate(n.created_at, { withTime: true })">
          {{ formatRelative(n.created_at) }}
        </time>
        <template v-if="showThreadTitle">
          <span aria-hidden="true"> · </span>
          <span class="noti__thread">{{ n.thread.title }}</span>
        </template>
      </span>
    </span>

    <span v-if="unread" class="noti__dot" aria-hidden="true" />
  </component>
</template>

<style scoped>
.noti {
  position: relative;
  display: flex;
  align-items: flex-start;
  gap: var(--sp-3);
  width: 100%;
  padding: var(--sp-4);
  color: var(--text);
  text-align: left;
  text-decoration: none;
  background: var(--surface);
  border-radius: var(--radius-md);
  transition: background-color var(--dur-fast) var(--ease);
}

.noti:hover {
  color: var(--text);
  background: var(--warm-100);
}

.noti.is-unread {
  background: var(--garden-50);
}

.noti.is-unread:hover {
  background: var(--garden-100);
}

.noti--compact {
  gap: var(--sp-3);
  padding: var(--sp-3);
}

.noti__visual {
  position: relative;
  flex-shrink: 0;
}

.noti__type-icon {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  font-size: var(--fs-20);
  background: var(--gold-soft);
  border-radius: 50%;
}

.noti--compact .noti__type-icon {
  width: 32px;
  height: 32px;
  font-size: var(--fs-16);
}

.noti__type-badge {
  position: absolute;
  right: -6px;
  bottom: -6px;
  display: grid;
  place-items: center;
  width: 20px;
  height: 20px;
  font-size: 11px;
  background: var(--surface);
  border-radius: 50%;
  box-shadow: var(--shadow-xs);
}

.noti__body {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: var(--sp-1);
  min-width: 0;
}

.noti__message {
  font-size: var(--fs-14);
  line-height: 1.5;
  color: var(--text-strong);
  overflow-wrap: anywhere;
}

.noti.is-unread .noti__message {
  font-weight: 600;
}

.noti__meta {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0 var(--sp-1);
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.noti__thread {
  min-width: 0;
  max-width: 100%;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.noti__dot {
  flex-shrink: 0;
  width: 8px;
  height: 8px;
  margin-top: 6px;
  background: var(--garden-500);
  border-radius: 50%;
}
</style>
