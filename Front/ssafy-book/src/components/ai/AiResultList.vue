<script setup>
/**
 * AiResultList — 추천 결과 3권(책 카드 + 추천 이유 + 👍/👎). source 가 FALLBACK 이면 대체 추천임을 알린다
 * (문구는 fallback_reason 에 따라 describeFallback 이 고른다).
 *
 * Props: result (필수) — {id, source:'AI'|'FALLBACK', fallback_reason?, items:[{book: BookList, reason}]}
 * Expose: focus() — 결과 제목으로 포커스(요청 완료 후 스크린리더 안내)
 */
import { computed, ref } from 'vue'

import BookCard from '@/components/book/BookCard.vue'
import AppIcon from '@/components/common/AppIcon.vue'
import Chip from '@/components/common/Chip.vue'
import AiFeedbackButtons from './AiFeedbackButtons.vue'
import { FALLBACK_RETRY_HINT, describeFallback } from './useRecommendation'

const props = defineProps({
  result: { type: Object, required: true },
})

const heading = ref(null)
const fallback = computed(() => describeFallback(props.result))
const isFallback = computed(() => Boolean(fallback.value))
const items = computed(() => (props.result.items ?? []).filter((item) => item?.book))

defineExpose({ focus: () => heading.value?.focus() })
</script>

<template>
  <section class="ai-results" aria-labelledby="ai-results-title">
    <header class="ai-results__header">
      <h2 id="ai-results-title" ref="heading" class="ai-results__title" tabindex="-1">
        당신을 위해 고른 {{ items.length }}권
      </h2>
      <Chip v-if="isFallback" tone="gold" size="sm">{{ fallback.label }}</Chip>
      <Chip v-else tone="garden" size="sm">
        <template #icon><AppIcon name="sparkles" :size="14" /></template>
        AI 추천
      </Chip>
    </header>

    <p v-if="isFallback" class="ai-results__notice" role="note">
      <AppIcon name="info" :size="18" />
      <span>
        {{ fallback.message }}
        <template v-if="fallback.retryable">{{ FALLBACK_RETRY_HINT }}</template>
      </span>
    </p>

    <ol class="ai-results__list" role="list">
      <li
        v-for="(item, index) in items"
        :key="`${result.id}-${item.book.id}`"
        class="ai-results__item"
      >
        <div class="ai-results__book">
          <BookCard :book="item.book" :rank="index + 1" :show-category="false" />
        </div>
        <div class="ai-results__body">
          <p class="ai-results__category">{{ item.book.category?.name }}</p>
          <p class="ai-results__reason-title">추천 이유</p>
          <p class="ai-results__reason">{{ item.reason }}</p>
          <AiFeedbackButtons
            class="ai-results__feedback"
            :log-id="result.id"
            :book-id="item.book.id"
            :book-title="item.book.title"
          />
        </div>
      </li>
    </ol>
  </section>
</template>

<style scoped>
.ai-results {
  display: flex;
  flex-direction: column;
  gap: var(--sp-5);
}

.ai-results__header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-3);
}

.ai-results__title {
  font-family: var(--font-serif);
  font-size: var(--fs-24);
}

.ai-results__title:focus-visible {
  box-shadow: none;
  text-decoration: underline;
}

.ai-results__notice {
  display: flex;
  align-items: flex-start;
  gap: var(--sp-2);
  padding: var(--sp-3) var(--sp-4);
  font-size: var(--fs-14);
  color: var(--warning-text);
  background: var(--gold-soft);
  border: 1px solid var(--gold);
  border-radius: var(--radius-md);
}

.ai-results__notice :deep(.app-icon) {
  flex-shrink: 0;
  margin-top: 2px;
}

.ai-results__list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  padding: 0;
  list-style: none;
}

.ai-results__item {
  display: grid;
  grid-template-columns: 132px 1fr;
  gap: var(--sp-5);
  padding: var(--sp-5);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
  animation: ai-result-in var(--dur) var(--ease) both;
}

.ai-results__item:nth-child(2) {
  animation-delay: 0.08s;
}

.ai-results__item:nth-child(3) {
  animation-delay: 0.16s;
}

.ai-results__body {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  min-width: 0;
}

.ai-results__category {
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--garden-600);
}

.ai-results__reason-title {
  font-size: var(--fs-14);
  font-weight: 700;
  color: var(--text-muted);
}

.ai-results__reason {
  color: var(--text-strong);
  line-height: 1.75;
  white-space: pre-line;
}

.ai-results__feedback {
  margin-top: auto;
  padding-top: var(--sp-2);
}

@keyframes ai-result-in {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
}

@media (max-width: 480px) {
  .ai-results__item {
    grid-template-columns: 96px 1fr;
    gap: var(--sp-4);
    padding: var(--sp-4);
  }
}
</style>
