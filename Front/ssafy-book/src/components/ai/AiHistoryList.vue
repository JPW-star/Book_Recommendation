<script setup>
/**
 * AiHistoryList — 지난 추천 기록 (GET /recommendations/history/, 페이지 번호 이동).
 *
 * Props: options — 조건 라벨 표시용 추천 선택지
 * Emits: start — 기록이 없을 때 '추천 받으러 가기'
 */
import { ref } from 'vue'

import { getRecommendationHistory } from '@/api/recommendations'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import Pagination from '@/components/common/Pagination.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import { usePaginatedList } from '@/composables/usePaginatedList'
import AiHistoryItem from './AiHistoryItem.vue'

defineProps({
  options: { type: Object, default: null },
})

const emit = defineEmits(['start'])

const PAGE_SIZE = 10
const list = usePaginatedList(getRecommendationHistory, { mode: 'replace', pageSize: PAGE_SIZE })
const page = ref(1)
const top = ref(null)

async function onPage(next) {
  await list.goTo(next)
  top.value?.scrollIntoView({ block: 'start' })
  top.value?.focus({ preventScroll: true })
}
</script>

<template>
  <div ref="top" class="history" tabindex="-1" :aria-busy="list.loading.value ? 'true' : 'false'">
    <div v-if="list.loading.value && !list.loaded.value" class="history__list">
      <span class="sr-only" role="status">추천 기록을 불러오는 중</span>
      <Skeleton v-for="n in 3" :key="n" height="180px" radius="lg" />
    </div>

    <EmptyState
      v-else-if="list.error.value"
      tone="error"
      icon="🥀"
      title="추천 기록을 불러오지 못했어요"
      :description="list.error.value.message"
    >
      <template #action>
        <BaseButton variant="secondary" @click="list.retry">다시 시도</BaseButton>
      </template>
    </EmptyState>

    <EmptyState
      v-else-if="list.isEmpty.value"
      icon="🌿"
      title="아직 받은 추천이 없어요"
      description="장르와 기분을 고르면 AI가 세 권을 골라 드려요."
    >
      <template #action>
        <BaseButton @click="emit('start')">추천 받으러 가기</BaseButton>
      </template>
    </EmptyState>

    <template v-else>
      <p class="history__count">추천 기록 {{ list.count.value }}건</p>
      <ol class="history__list" role="list">
        <li v-for="entry in list.items.value" :key="entry.id">
          <AiHistoryItem :entry="entry" :options="options" />
        </li>
      </ol>
      <Pagination
        v-if="list.totalPages.value > 1"
        v-model="page"
        class="history__pagination"
        :total-pages="list.totalPages.value"
        aria-label="추천 기록 페이지"
        @change="onPage"
      />
    </template>
  </div>
</template>

<style scoped>
.history:focus-visible {
  box-shadow: none;
}

.history__count {
  margin-bottom: var(--sp-3);
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.history__list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  padding: 0;
  list-style: none;
}

.history__pagination {
  margin-top: var(--sp-8);
}
</style>
