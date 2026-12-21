<script setup>
/**
 * 알림 센터 (명세 §4.6). 필터(전체/안 읽음, ?filter=unread 와 동기화), 무한 스크롤, 누르면 읽음 처리,
 * '모두 읽음'. 읽지 않은 개수는 notifications 스토어와 맞춘다. 폴링으로 새 알림이 생기면 새로고침 버튼을 띄운다.
 */
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { listNotifications } from '@/api/notifications'
import { usePaginatedList } from '@/composables/usePaginatedList'
import { useToast } from '@/composables/useToast'
import { useNotificationStore } from '@/stores/notifications'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import TabNav from '@/components/common/TabNav.vue'
import PageShell from '@/components/layout/PageShell.vue'
import NotificationList from '@/components/notification/NotificationList.vue'

const route = useRoute()
const router = useRouter()
const toast = useToast()
const store = useNotificationStore()

const TAB_PREFIX = 'notification-filter'
const filter = computed({
  get: () => (route.query.filter === 'unread' ? 'unread' : 'all'),
  set: (value) =>
    router.replace({
      query: { ...route.query, filter: value === 'unread' ? 'unread' : undefined },
    }),
})
const tabs = computed(() => [
  { value: 'all', label: '전체' },
  { value: 'unread', label: '안 읽음', count: store.unreadCount || undefined },
])

const list = usePaginatedList(listNotifications, {
  params: () => (filter.value === 'unread' ? { unread: true } : {}),
  mode: 'append',
})

/* 목록을 불러온 시점보다 읽지 않은 알림이 늘면(폴링) 새로고침을 권한다. */
const baseline = ref(store.unreadCount)
const hasNew = computed(() => list.loaded.value && store.unreadCount > baseline.value)
watch(
  () => list.loading.value,
  (loading) => {
    if (!loading && list.page.value <= 1) baseline.value = store.unreadCount
  },
)
watch(
  () => store.unreadCount,
  (count) => {
    if (count < baseline.value) baseline.value = count
  },
)

function refresh() {
  baseline.value = store.unreadCount
  store.fetchUnreadCount()
  list.reload()
}

onMounted(() => store.fetchUnreadCount())

function setRead(id, isRead) {
  list.updateItem(
    (n) => n.id === id,
    (n) => ({ ...n, is_read: isRead }),
  )
}

async function onActivate(notification) {
  if (notification.is_read) return
  setRead(notification.id, true)
  try {
    await store.markRead(notification.id, { wasUnread: true })
  } catch {
    setRead(notification.id, false)
  }
}

const hasUnreadInList = computed(() => list.items.value.some((n) => !n.is_read))
const markingAll = ref(false)

async function markAllRead() {
  markingAll.value = true
  try {
    await store.markAllRead()
    list.updateItem(
      () => true,
      (n) => (n.is_read ? n : { ...n, is_read: true }),
    )
    baseline.value = 0
    toast.success('모든 알림을 읽음으로 표시했어요.')
  } catch (error) {
    toast.error(error)
  } finally {
    markingAll.value = false
  }
}
</script>

<template>
  <PageShell width="narrow">
    <PageHeader title="알림" description="내 정원에 찾아온 소식을 모아 봤어요.">
      <template #actions>
        <BaseButton
          variant="secondary"
          size="sm"
          :loading="markingAll"
          :disabled="!store.unreadCount && !hasUnreadInList"
          @click="markAllRead"
        >
          <template #icon><AppIcon name="check" :size="16" /></template>
          모두 읽음
        </BaseButton>
      </template>
      <TabNav
        v-model="filter"
        :tabs="tabs"
        :id-prefix="TAB_PREFIX"
        aria-label="알림 필터"
        variant="pill"
      />
    </PageHeader>

    <section
      :id="`${TAB_PREFIX}-panel-${filter}`"
      class="notifications"
      role="tabpanel"
      :aria-labelledby="`${TAB_PREFIX}-tab-${filter}`"
      :aria-busy="list.loading.value ? 'true' : 'false'"
    >
      <div v-if="hasNew" class="notifications__new">
        <BaseButton variant="subtle" size="sm" @click="refresh">
          <template #icon><AppIcon name="refresh" :size="16" /></template>
          새 알림이 있어요 · 새로고침
        </BaseButton>
      </div>

      <NotificationList
        :list="list"
        :filter="filter"
        @activate="onActivate"
        @show-all="filter = 'all'"
      />
    </section>
  </PageShell>
</template>

<style scoped>
.notifications {
  margin-top: var(--sp-6);
}

.notifications__new {
  display: flex;
  justify-content: center;
  margin-bottom: var(--sp-4);
}
</style>
