<script setup>
/**
 * AiHistoryItem — 지난 추천 한 건: 요청 시각, 조건(장르·분위기·난이도·추가 요청), 추천된 책과 이유, 👍/👎.
 *
 * Props
 * - entry (필수): {id, params:{category, category_name, mood, difficulty, extra_request?}, source,
 *   fallback_reason?, items:[RecItem + feedback(1|-1|null)], created_at}.
 *   category 가 null 이면 '전체 분야'로 받은 추천이다. 대체 추천 문구는 describeFallback 이 고른다.
 * - options: 추천 선택지(라벨 표시용) {categories, moods, difficulties}
 */
import { computed } from 'vue'

import BookCard from '@/components/book/BookCard.vue'
import Chip from '@/components/common/Chip.vue'
import { formatDate, formatRelative } from '@/utils/format'
import AiFeedbackButtons from './AiFeedbackButtons.vue'
import { ALL_CATEGORIES_LABEL, describeFallback } from './useRecommendation'
import { labelOf } from './useRecommendationOptions'

const props = defineProps({
  entry: { type: Object, required: true },
  options: { type: Object, default: null },
})

const params = computed(() => props.entry.params ?? {})
const categoryName = computed(() => {
  const category = params.value.category
  if (category === null || category === undefined || category === '') return ALL_CATEGORIES_LABEL
  const id = Number(category)
  return (
    params.value.category_name ??
    props.options?.categories?.find((c) => c.id === id)?.name ??
    `장르 #${category}`
  )
})
/** 저장된 피드백 1 | -1 | null */
const feedbackOf = (item) => (item.feedback === 1 || item.feedback === -1 ? item.feedback : null)
const conditions = computed(() =>
  [
    categoryName.value,
    labelOf(props.options?.moods, params.value.mood),
    labelOf(props.options?.difficulties, params.value.difficulty),
  ].filter(Boolean),
)
const items = computed(() => (props.entry.items ?? []).filter((item) => item?.book))
/** 지난 기록이라 '다시 시도' 안내는 붙이지 않는다. */
const fallback = computed(() => describeFallback(props.entry))
</script>

<template>
  <article class="history-item" :aria-labelledby="`history-${entry.id}-title`">
    <header class="history-item__header">
      <h3 :id="`history-${entry.id}-title`" class="history-item__title">
        <time
          :datetime="entry.created_at"
          :title="formatDate(entry.created_at, { withTime: true })"
        >
          {{ formatRelative(entry.created_at) }}
        </time>
        <span class="sr-only">에 받은 추천</span>
      </h3>
      <Chip v-if="fallback" tone="gold" size="sm">{{ fallback.label }}</Chip>
    </header>
    <p v-if="fallback" class="history-item__fallback">{{ fallback.message }}</p>

    <ul class="history-item__conditions" role="list" aria-label="추천 조건">
      <li v-for="condition in conditions" :key="condition">
        <Chip tone="garden" size="sm">{{ condition }}</Chip>
      </li>
    </ul>
    <p v-if="params.extra_request" class="history-item__extra">
      <span class="sr-only">추가 요청: </span>“{{ params.extra_request }}”
    </p>

    <ol class="history-item__books" role="list">
      <li v-for="item in items" :key="item.book.id" class="history-item__book">
        <BookCard :book="item.book" variant="compact" :heading-level="4" :show-rating="false" />
        <p v-if="item.reason" class="history-item__reason">{{ item.reason }}</p>
        <AiFeedbackButtons
          class="history-item__feedback"
          :log-id="entry.id"
          :book-id="item.book.id"
          :book-title="item.book.title"
          :initial-value="feedbackOf(item)"
        />
      </li>
    </ol>
  </article>
</template>

<style scoped>
.history-item {
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
  padding: var(--sp-5);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
}

.history-item__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp-3);
}

.history-item__title {
  font-size: var(--fs-16);
}

.history-item__conditions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-2);
  padding: 0;
  list-style: none;
}

.history-item__fallback {
  margin-top: calc(var(--sp-2) * -1);
  font-size: var(--fs-12);
  color: var(--warning-text);
}

.history-item__extra {
  font-size: var(--fs-14);
  color: var(--text);
  font-style: italic;
}

.history-item__books {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--sp-3);
  margin-top: var(--sp-1);
  padding: 0;
  list-style: none;
}

.history-item__book {
  display: flex;
  flex-direction: column;
  gap: var(--sp-1);
  min-width: 0;
  padding: var(--sp-1);
  background: var(--surface-muted);
  border-radius: var(--radius-md);
}

.history-item__reason {
  padding: 0 var(--sp-2) var(--sp-2);
  font-size: var(--fs-12);
  color: var(--text-muted);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  overflow: hidden;
}

.history-item__feedback {
  flex-wrap: wrap;
  margin-top: auto;
  padding: 0 var(--sp-2) var(--sp-2);
}

@media (max-width: 768px) {
  .history-item {
    padding: var(--sp-4);
  }

  .history-item__books {
    grid-template-columns: 1fr;
  }
}
</style>
