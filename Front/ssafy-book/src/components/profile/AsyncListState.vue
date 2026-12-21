<script setup>
/**
 * AsyncListState — 페이지네이션 목록의 네 가지 상태(로딩 / 에러 / 빈 목록 / 항목)를 한 곳에서 그린다.
 * 불러온 항목을 모두 지웠어도 다음 페이지가 남아 있으면 빈 안내 대신 목록 끝(무한 스크롤·더 보기)을 보여 준다.
 *
 * Props
 * - list (필수): reactive(usePaginatedList(...))
 * - layout: 'list' | 'grid' — 로딩 자리표시자 배치
 * - skeletonCount, skeletonHeight(list), skeletonAspect(grid, 예: '2 / 3')
 * - loadingLabel, errorTitle, emptyIcon, emptyTitle, emptyDescription, endText
 * - manual: 무한 스크롤 대신 '더 보기' 버튼(ListFooter 참고)
 * - compact: EmptyState 여백 축소
 *
 * Slots: default({ items }) — 항목 렌더링, empty-action — 빈 목록 안내 아래 버튼
 */
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import ListFooter from './ListFooter.vue'

defineProps({
  list: { type: Object, required: true },
  layout: { type: String, default: 'list', validator: (v) => ['list', 'grid'].includes(v) },
  skeletonCount: { type: Number, default: 3 },
  skeletonHeight: { type: String, default: '120px' },
  skeletonAspect: { type: String, default: '2 / 3' },
  loadingLabel: { type: String, default: '불러오는 중' },
  errorTitle: { type: String, default: '목록을 불러오지 못했어요' },
  emptyIcon: { type: String, default: '🌱' },
  emptyTitle: { type: String, required: true },
  emptyDescription: { type: String, default: '' },
  endText: { type: String, default: '' },
  manual: { type: Boolean, default: false },
  compact: { type: Boolean, default: false },
  headingLevel: { type: Number, default: 3 },
})
</script>

<template>
  <div class="list-state">
    <template v-if="list.items.length || (list.loaded && list.hasMore && !list.error)">
      <slot :items="list.items" />
      <ListFooter :list="list" :manual="manual" :end-text="endText" />
    </template>

    <EmptyState
      v-else-if="list.error"
      tone="error"
      icon="🥀"
      :title="errorTitle"
      :description="list.error.message"
      :heading-level="headingLevel"
      :compact="compact"
    >
      <template #action>
        <BaseButton variant="secondary" @click="list.retry()">다시 시도</BaseButton>
      </template>
    </EmptyState>

    <div
      v-else-if="!list.loaded || list.loading"
      class="list-state__loading"
      :class="`list-state__loading--${layout}`"
      aria-busy="true"
    >
      <span class="sr-only" role="status">{{ loadingLabel }}</span>
      <template v-for="n in skeletonCount" :key="n">
        <div v-if="layout === 'grid'" class="list-state__grid-item">
          <Skeleton :aspect="skeletonAspect" />
          <Skeleton variant="text" :lines="2" />
        </div>
        <Skeleton v-else :height="skeletonHeight" radius="lg" />
      </template>
    </div>

    <EmptyState
      v-else
      :icon="emptyIcon"
      :title="emptyTitle"
      :description="emptyDescription"
      :heading-level="headingLevel"
      :compact="compact"
    >
      <template v-if="$slots['empty-action']" #action>
        <slot name="empty-action" />
      </template>
    </EmptyState>
  </div>
</template>

<style scoped>
.list-state__loading {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.list-state__loading--grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: var(--sp-6);
}

.list-state__grid-item {
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
}
</style>
