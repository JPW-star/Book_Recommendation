<script setup>
/**
 * BrowseResults — GET /books/ 결과 목록(무한 스크롤 + '더 보기' 버튼 대체 수단).
 * params 가 바뀌면 처음부터 다시 불러온다(이전 요청은 취소). 로딩·빈 결과·에러·추가 로딩 실패 상태를 모두 그린다.
 *
 * Props
 * - params (필수): toApiParams() 결과 {search?, category?, ordering}
 * - filtered: 필터가 걸려 있으면 빈 결과에 '필터 초기화' 버튼
 * Emits: reset
 */
import { computed, ref } from 'vue'

import { listBooks } from '@/api/books'
import { useInfiniteScroll } from '@/composables/useInfiniteScroll'
import { usePaginatedList } from '@/composables/usePaginatedList'
import { formatNumber } from '@/utils/format'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import Spinner from '@/components/common/Spinner.vue'
import BookGrid from '@/components/book/BookGrid.vue'

const props = defineProps({
  params: { type: Object, required: true },
  filtered: { type: Boolean, default: false },
})

const emit = defineEmits(['reset'])

const PAGE_SIZE = 24

const list = usePaginatedList(listBooks, { params: () => props.params, pageSize: PAGE_SIZE })
const { items, count, loading, error, hasMore, loaded, isEmpty } = list

/** 페이지 사이에 순서가 바뀌어 같은 책이 두 번 오면 한 번만 보여 준다. */
const books = computed(() => {
  const seen = new Set()
  return items.value.filter((book) => (seen.has(book.id) ? false : seen.add(book.id)))
})

const initialLoading = computed(() => loading.value && !items.value.length)

const statusText = computed(() => {
  if (initialLoading.value) return '도서를 불러오는 중이에요.'
  if (!loaded.value) return ''
  return `총 ${formatNumber(count.value)}권`
})

const sentinel = ref(null)
useInfiniteScroll(sentinel, list.loadMore, {
  enabled: () => loaded.value && hasMore.value && !error.value,
})
</script>

<template>
  <section class="results" aria-labelledby="results-heading">
    <div class="results__bar">
      <h2 id="results-heading" class="sr-only">검색 결과</h2>
      <p class="results__count" role="status">{{ statusText }}</p>
    </div>

    <div v-if="initialLoading" aria-busy="true">
      <BookGrid :books="[]" loading :skeleton-count="12" />
    </div>
    <EmptyState
      v-else-if="error && !items.length"
      tone="error"
      icon="⚠️"
      title="도서를 불러오지 못했어요"
      :description="error.message"
    >
      <template #action>
        <BaseButton variant="secondary" @click="list.retry">다시 시도</BaseButton>
      </template>
    </EmptyState>
    <EmptyState
      v-else-if="isEmpty"
      icon="🔍"
      title="조건에 맞는 책이 없어요"
      description="검색어를 바꾸거나 필터를 초기화해 보세요."
    >
      <template v-if="filtered" #action>
        <BaseButton variant="secondary" @click="emit('reset')">필터 초기화</BaseButton>
      </template>
    </EmptyState>
    <template v-else>
      <BookGrid :books="books" :eager-count="6" label="도서 목록" />

      <div class="results__more" :aria-busy="loading ? 'true' : undefined">
        <p v-if="error" class="results__error" role="alert">
          {{ error.message }}
          <BaseButton variant="secondary" size="sm" @click="list.retry">다시 시도</BaseButton>
        </p>
        <Spinner v-else-if="loading" label="도서를 더 불러오는 중" />
        <BaseButton v-else-if="hasMore" variant="secondary" @click="list.loadMore">
          더 보기
        </BaseButton>
        <p v-else-if="books.length > PAGE_SIZE" class="results__end">모든 도서를 다 봤어요.</p>
      </div>
      <div ref="sentinel" class="results__sentinel" aria-hidden="true" />
    </template>
  </section>
</template>

<style scoped>
.results {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.results__bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 24px;
}

.results__count {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-muted);
}

.results__more {
  display: flex;
  justify-content: center;
  min-height: 48px;
}

.results__error {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: var(--sp-3);
  font-size: var(--fs-14);
  color: var(--danger-strong);
}

.results__end {
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.results__sentinel {
  height: 1px;
}
</style>
