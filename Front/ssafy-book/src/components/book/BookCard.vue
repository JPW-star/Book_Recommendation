<script setup>
/**
 * BookCard — 도서 카드 하나로 기존 6가지 변형을 대체한다. 카드 전체가 /books/:id 로 가는 링크다(stretched link).
 *
 * Props
 * - book (필수): BookList | BookMini  ({id, title, author, cover, category?, customer_review_rank?, rating_avg?, rating_count?, publisher?, pubdate?})
 * - variant: 'grid'(세로 카드, 기본) | 'compact'(가로 한 줄) | 'hero'(큰 가로 카드)
 * - rank: 순위 숫자 배지(베스트·랭킹 목록)
 * - showCategory / showRating: 기본 true
 * - headingLevel: 제목 태그 수준(기본 3)
 * - eager: 표지 lazy 로딩 끄기(첫 화면)
 *
 * Slots
 * - meta: 제목 아래 추가 정보(서재 상태 칩 등)
 * - actions: 카드 위에 올라가는 버튼(링크보다 위 레이어) — 예: 서재 담기
 * - description: hero 변형의 설명 영역
 */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import { getDisplayRating } from '@/utils/format'
import BookCover from '@/components/common/BookCover.vue'
import StarRating from '@/components/common/StarRating.vue'

const props = defineProps({
  book: { type: Object, required: true },
  variant: {
    type: String,
    default: 'grid',
    validator: (v) => ['grid', 'compact', 'hero'].includes(v),
  },
  rank: { type: Number, default: null },
  showCategory: { type: Boolean, default: true },
  showRating: { type: Boolean, default: true },
  headingLevel: { type: Number, default: 3 },
  eager: { type: Boolean, default: false },
})

const to = computed(() => ({ name: 'bookDetail', params: { id: props.book.id } }))
const rating = computed(() => getDisplayRating(props.book))
const categoryName = computed(() => props.book.category?.name ?? '')
const year = computed(() => (props.book.pubdate ? String(props.book.pubdate).slice(0, 4) : ''))
</script>

<template>
  <article class="book-card" :class="`book-card--${variant}`">
    <div class="book-card__media">
      <BookCover
        :src="book.cover"
        :title="book.title"
        :author="book.author"
        :eager="eager"
        :rounded="variant === 'compact' ? 'sm' : 'md'"
        decorative
      />
      <span v-if="rank" class="book-card__rank" aria-hidden="true">{{ rank }}</span>
    </div>

    <div class="book-card__body">
      <p v-if="showCategory && categoryName && variant !== 'compact'" class="book-card__category">
        {{ categoryName }}
      </p>
      <component :is="`h${headingLevel}`" class="book-card__title">
        <RouterLink :to="to" class="book-card__link">
          <span v-if="rank" class="sr-only">{{ rank }}위 </span>{{ book.title }}
        </RouterLink>
      </component>
      <p class="book-card__author">
        {{ book.author }}
        <template v-if="variant === 'hero' && book.publisher">
          <span aria-hidden="true"> · </span>{{ book.publisher }}
        </template>
        <template v-if="variant === 'hero' && year">
          <span aria-hidden="true"> · </span>{{ year }}
        </template>
      </p>
      <div v-if="variant === 'hero' && $slots.description" class="book-card__description">
        <slot name="description" />
      </div>
      <StarRating
        v-if="showRating && rating.value > 0"
        class="book-card__rating"
        :model-value="rating.value"
        :count="rating.source === 'users' ? rating.count : null"
        :label="rating.source === 'aladin' ? '알라딘 평점' : '독자 별점'"
        :size="variant === 'hero' ? 'md' : 'sm'"
        show-value
      />
      <div v-if="$slots.meta" class="book-card__meta">
        <slot name="meta" />
      </div>
    </div>

    <div v-if="$slots.actions" class="book-card__actions">
      <slot name="actions" />
    </div>
  </article>
</template>

<style scoped>
.book-card {
  position: relative;
  display: flex;
  min-width: 0;
}

.book-card__link {
  color: inherit;
  text-decoration: none;
}

.book-card__link::after {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 0;
  border-radius: inherit;
}

.book-card__link:focus-visible {
  box-shadow: none;
}

.book-card:has(.book-card__link:focus-visible) {
  box-shadow: var(--focus-ring);
}

.book-card__media {
  position: relative;
  flex-shrink: 0;
}

.book-card__body {
  display: flex;
  flex-direction: column;
  gap: var(--sp-1);
  min-width: 0;
}

.book-card__category {
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--garden-600);
}

.book-card__title {
  font-size: var(--fs-16);
  font-weight: 700;
  line-height: 1.4;
  color: var(--text-strong);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  overflow: hidden;
  /* 띄어쓰기 없는 긴 제목도 카드 폭을 넘기지 않는다 */
  overflow-wrap: anywhere;
}

/* 한 줄 말줄임. 부모(.book-card__body)가 min-width:0 이라 카드 폭 안에서 잘린다 */
.book-card__author {
  max-width: 100%;
  font-size: var(--fs-14);
  color: var(--text-muted);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.book-card__rating {
  margin-top: var(--sp-1);
}

.book-card__meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-1);
  margin-top: var(--sp-1);
  min-width: 0;
}

.book-card__actions {
  position: relative;
  z-index: 1;
}

.book-card__rank {
  position: absolute;
  top: calc(var(--sp-2) * -1);
  left: calc(var(--sp-2) * -1);
  display: grid;
  place-items: center;
  min-width: 32px;
  height: 32px;
  padding: 0 var(--sp-1);
  font-family: var(--font-serif);
  font-weight: 700;
  color: var(--text-inverse);
  background: var(--garden-700);
  border: 2px solid var(--surface);
  border-radius: var(--radius-pill);
  box-shadow: var(--shadow-sm);
}

/* ---------- grid ---------- */
.book-card--grid {
  flex-direction: column;
  gap: var(--sp-3);
  border-radius: var(--radius-md);
}

.book-card--grid .book-card__media :deep(.cover) {
  transition:
    transform var(--dur) var(--ease),
    box-shadow var(--dur) var(--ease);
}

.book-card--grid:hover .book-card__media :deep(.cover) {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}

.book-card--grid:hover .book-card__title {
  color: var(--garden-600);
}

.book-card--grid .book-card__actions {
  margin-top: auto;
}

/* ---------- compact ---------- */
.book-card--compact {
  align-items: center;
  gap: var(--sp-3);
  padding: var(--sp-2);
  border-radius: var(--radius-md);
  transition: background-color var(--dur-fast) var(--ease);
}

.book-card--compact:hover {
  background: var(--garden-50);
}

.book-card--compact .book-card__media {
  width: 56px;
}

.book-card--compact .book-card__body {
  flex: 1;
  gap: 2px;
}

.book-card--compact .book-card__title {
  font-size: var(--fs-14);
  -webkit-line-clamp: 1;
  line-clamp: 1;
}

.book-card--compact .book-card__rank {
  position: static;
  order: -1;
  min-width: 28px;
  height: 28px;
  font-size: var(--fs-14);
  background: none;
  border: 0;
  box-shadow: none;
  color: var(--garden-700);
}

/* ---------- hero ---------- */
.book-card--hero {
  align-items: flex-start;
  gap: var(--sp-6);
  padding: var(--sp-6);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-sm);
  transition: box-shadow var(--dur) var(--ease);
}

.book-card--hero:hover {
  box-shadow: var(--shadow-md);
}

.book-card--hero .book-card__media {
  width: clamp(120px, 22%, 180px);
}

.book-card--hero .book-card__body {
  flex: 1;
  gap: var(--sp-2);
}

.book-card--hero .book-card__title {
  font-family: var(--font-serif);
  font-size: var(--fs-24);
}

.book-card--hero .book-card__description {
  color: var(--text);
  font-size: var(--fs-14);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  overflow: hidden;
}

.book-card--hero .book-card__actions {
  align-self: flex-end;
}

@media (max-width: 480px) {
  .book-card--hero {
    flex-direction: column;
    padding: var(--sp-4);
  }

  .book-card--hero .book-card__media {
    width: 120px;
  }

  .book-card--hero .book-card__title {
    font-size: var(--fs-20);
  }
}
</style>
