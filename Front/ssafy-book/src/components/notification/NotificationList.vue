<script setup>
/**
 * NotificationList — 알림 센터의 목록 영역: 로딩(Skeleton) · 에러(다시 시도) · 빈 상태 · 목록 + 무한 스크롤.
 *
 * Props
 * - list (필수): usePaginatedList 가 돌려준 객체(items, loading, loaded, error, hasMore, isEmpty, loadMore, retry)
 * - filter: 'all' | 'unread' — 빈 상태 문구가 달라진다
 * Emits: activate(notification), show-all(안 읽음 필터에서 '전체 알림 보기')
 */
import { computed, ref } from 'vue'

import { useInfiniteScroll } from '@/composables/useInfiniteScroll'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import Spinner from '@/components/common/Spinner.vue'
import NotificationItem from './NotificationItem.vue'

const props = defineProps({
  list: { type: Object, required: true },
  filter: { type: String, default: 'all' },
})

const emit = defineEmits(['activate', 'show-all'])

const sentinel = ref(null)
useInfiniteScroll(sentinel, () => props.list.loadMore(), {
  enabled: () => props.list.loaded.value && props.list.hasMore.value && !props.list.error.value,
})

const emptyCopy = computed(() =>
  props.filter === 'unread'
    ? {
        icon: '🍃',
        title: '읽지 않은 알림이 없어요',
        description: '새 소식이 오면 여기에 모아 둘게요.',
      }
    : {
        icon: '🔔',
        title: '아직 알림이 없어요',
        description: '기록을 남기고 이웃을 팔로우하면 정원에 소식이 찾아와요.',
      },
)
</script>

<template>
  <ul v-if="!list.loaded.value && list.loading.value" class="n-list list-reset">
    <li v-for="i in 6" :key="i" class="n-list__skeleton">
      <Skeleton variant="circle" height="40px" />
      <Skeleton variant="text" :lines="2" />
    </li>
  </ul>

  <EmptyState
    v-else-if="list.error.value && !list.items.value.length"
    tone="error"
    icon="🥀"
    title="알림을 불러오지 못했어요"
    :description="list.error.value.message"
  >
    <template #action><BaseButton @click="list.retry()">다시 시도</BaseButton></template>
  </EmptyState>

  <EmptyState
    v-else-if="list.isEmpty.value"
    :icon="emptyCopy.icon"
    :title="emptyCopy.title"
    :description="emptyCopy.description"
  >
    <template v-if="filter === 'unread'" #action>
      <BaseButton variant="secondary" @click="emit('show-all')">전체 알림 보기</BaseButton>
    </template>
  </EmptyState>

  <template v-else>
    <ul class="n-list list-reset">
      <li v-for="item in list.items.value" :key="item.id">
        <NotificationItem :notification="item" @activate="emit('activate', $event)" />
      </li>
    </ul>

    <div ref="sentinel" aria-hidden="true" />
    <Spinner v-if="list.loading.value" centered label="알림을 더 불러오는 중" />
    <div v-else-if="list.error.value" class="n-list__more-error" role="alert">
      <p>{{ list.error.value.message }}</p>
      <BaseButton variant="secondary" size="sm" @click="list.retry()">다시 시도</BaseButton>
    </div>
    <p v-else-if="!list.hasMore.value" class="n-list__end">모든 알림을 확인했어요 🌿</p>
  </template>
</template>

<style scoped>
.n-list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  padding: var(--sp-2);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
}

.n-list__skeleton {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  padding: var(--sp-4);
}

.n-list__more-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-2);
  margin-top: var(--sp-6);
  font-size: var(--fs-14);
  color: var(--danger-strong);
}

.n-list__end {
  margin-top: var(--sp-6);
  font-size: var(--fs-14);
  color: var(--text-muted);
  text-align: center;
}

@media (max-width: 480px) {
  .n-list {
    padding: var(--sp-1);
  }
}
</style>
