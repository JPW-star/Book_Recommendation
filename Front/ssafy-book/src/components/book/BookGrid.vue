<script setup>
/**
 * BookGrid — BookCard 목록(반응형 그리드). 첫 로딩에는 같은 모양의 스켈레톤을 그린다.
 *
 * Props
 * - books (필수): BookList[]
 * - loading: true 이고 books 가 비어 있으면 스켈레톤 표시
 * - skeletonCount: 스켈레톤 개수(기본 12)
 * - variant: 'grid'(기본) | 'compact'
 * - eagerCount: 앞에서 몇 장의 표지를 lazy 로딩 없이 불러올지(첫 화면)
 * - headingLevel: 카드 제목 수준(기본 3)
 * - label: 목록 이름(aria-label)
 *
 * Slots: meta({ book, index }) — 카드 제목 아래 추가 정보
 */
import BookCard from './BookCard.vue'
import BookCardSkeleton from './BookCardSkeleton.vue'

defineProps({
  books: { type: Array, required: true },
  loading: { type: Boolean, default: false },
  skeletonCount: { type: Number, default: 12 },
  variant: { type: String, default: 'grid', validator: (v) => ['grid', 'compact'].includes(v) },
  eagerCount: { type: Number, default: 0 },
  headingLevel: { type: Number, default: 3 },
  label: { type: String, default: '' },
})
</script>

<template>
  <div
    v-if="loading && !books.length"
    class="book-grid"
    :class="`book-grid--${variant}`"
    aria-hidden="true"
  >
    <BookCardSkeleton v-for="n in skeletonCount" :key="n" :variant="variant" />
  </div>
  <ul v-else class="book-grid" :class="`book-grid--${variant}`" :aria-label="label || undefined">
    <li v-for="(book, index) in books" :key="book.id" class="book-grid__item">
      <BookCard
        :book="book"
        :variant="variant"
        :eager="index < eagerCount"
        :heading-level="headingLevel"
      >
        <template v-if="$slots.meta" #meta>
          <slot name="meta" :book="book" :index="index" />
        </template>
      </BookCard>
    </li>
  </ul>
</template>

<style scoped>
.book-grid {
  display: grid;
  gap: var(--sp-8) var(--sp-6);
  list-style: none;
  margin: 0;
  padding: 0;
}

.book-grid--grid {
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
}

.book-grid--compact {
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: var(--sp-2) var(--sp-4);
}

.book-grid__item {
  display: flex;
  min-width: 0;
}

.book-grid__item > * {
  flex: 1;
}

@media (max-width: 480px) {
  .book-grid--grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: var(--sp-6) var(--sp-4);
  }
}
</style>
