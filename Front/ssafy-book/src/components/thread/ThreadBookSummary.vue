<script setup>
/**
 * ThreadBookSummary — 스레드가 다루는 책 요약 카드(표지·제목·저자). 카드 전체가 도서 상세로 가는 링크다.
 *
 * Props
 * - book (필수): BookMini | BookDetail {id, title, author, cover, publisher?, category?}
 * - label: 카드 위 작은 라벨(기본 '이 책에 대한 기록')
 */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import AppIcon from '@/components/common/AppIcon.vue'
import BookCover from '@/components/common/BookCover.vue'

const props = defineProps({
  book: { type: Object, required: true },
  label: { type: String, default: '이 책에 대한 기록' },
})

const to = computed(() => ({ name: 'bookDetail', params: { id: props.book.id } }))
const sub = computed(() =>
  [props.book.author, props.book.publisher, props.book.category?.name].filter(Boolean).join(' · '),
)
</script>

<template>
  <RouterLink :to="to" class="book-summary">
    <BookCover
      class="book-summary__cover"
      :src="book.cover"
      :title="book.title"
      :author="book.author"
      rounded="sm"
      decorative
    />
    <span class="book-summary__text">
      <span class="book-summary__label">{{ label }}</span>
      <span class="book-summary__title">{{ book.title }}</span>
      <span v-if="sub" class="book-summary__sub">{{ sub }}</span>
    </span>
    <AppIcon class="book-summary__arrow" name="chevron-right" :size="20" />
  </RouterLink>
</template>

<style scoped>
.book-summary {
  display: flex;
  align-items: center;
  gap: var(--sp-4);
  padding: var(--sp-3) var(--sp-4);
  color: inherit;
  text-decoration: none;
  background: var(--warm-100);
  border: 1px solid var(--warm-200);
  border-radius: var(--radius-lg);
  transition:
    background-color var(--dur-fast) var(--ease),
    border-color var(--dur-fast) var(--ease);
}

.book-summary:hover {
  color: inherit;
  background: var(--garden-50);
  border-color: var(--garden-200);
}

.book-summary__cover {
  width: 56px;
  flex-shrink: 0;
  box-shadow: var(--shadow-xs);
}

.book-summary__text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
  min-width: 0;
}

.book-summary__label {
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--garden-600);
}

.book-summary__title {
  font-weight: 700;
  line-height: 1.4;
  color: var(--text-strong);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  overflow: hidden;
}

.book-summary__sub {
  font-size: var(--fs-14);
  color: var(--text-muted);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.book-summary__arrow {
  flex-shrink: 0;
  color: var(--text-muted);
  transition: transform var(--dur-fast) var(--ease);
}

.book-summary:hover .book-summary__arrow {
  transform: translateX(2px);
}
</style>
