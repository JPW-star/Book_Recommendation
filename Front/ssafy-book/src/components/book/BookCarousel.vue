<script setup>
/**
 * BookCarousel — 가로 스크롤(scroll-snap) 도서 목록 + 이전/다음 버튼. 자동으로 넘어가지 않는다(WCAG 2.2.2).
 * 키보드 사용자는 카드 링크를 Tab 으로 지나가면 자연스럽게 스크롤되고, 버튼으로 한 화면씩 넘길 수도 있다.
 * 끝에 닿은 버튼은 aria-disabled 로 두어 포커스를 잃지 않는다.
 *
 * Props
 * - books (필수): BookList[]
 * - label (필수): 목록 이름(예: '이번 주 인기 도서') — 목록 aria-label 과 버튼 이름에 쓴다
 * - loading: books 가 비어 있으면 스켈레톤
 * - skeletonCount: 기본 6
 * - showRank: 1부터 순위 배지
 * - headingLevel: 카드 제목 수준(기본 3)
 *
 * Slots: meta({ book, index }) — 카드 제목 아래(추천 이유 등)
 */
import { nextTick, ref, useId, watch } from 'vue'

import AppIcon from '@/components/common/AppIcon.vue'
import BookCard from './BookCard.vue'
import BookCardSkeleton from './BookCardSkeleton.vue'
import { useScrollCarousel } from './useScrollCarousel'

const props = defineProps({
  books: { type: Array, required: true },
  label: { type: String, required: true },
  loading: { type: Boolean, default: false },
  skeletonCount: { type: Number, default: 6 },
  showRank: { type: Boolean, default: false },
  headingLevel: { type: Number, default: 3 },
})

const trackId = `carousel-${useId()}`
const track = ref(null)
const { canPrev, canNext, prev, next, update } = useScrollCarousel(track)

watch(
  () => [props.books.length, props.loading],
  () => nextTick(update),
)
</script>

<template>
  <div class="carousel">
    <div v-if="books.length" class="carousel__controls">
      <button
        type="button"
        class="carousel__button"
        :aria-controls="trackId"
        :aria-disabled="String(!canPrev)"
        :aria-label="`${label} 이전 목록 보기`"
        @click="prev"
      >
        <AppIcon name="chevron-left" :size="20" />
      </button>
      <button
        type="button"
        class="carousel__button"
        :aria-controls="trackId"
        :aria-disabled="String(!canNext)"
        :aria-label="`${label} 다음 목록 보기`"
        @click="next"
      >
        <AppIcon name="chevron-right" :size="20" />
      </button>
    </div>

    <div v-if="loading && !books.length" class="carousel__track" aria-hidden="true">
      <div v-for="n in skeletonCount" :key="n" class="carousel__item">
        <BookCardSkeleton />
      </div>
    </div>
    <ul v-else :id="trackId" ref="track" class="carousel__track" :aria-label="label">
      <li v-for="(book, index) in books" :key="book.id" class="carousel__item">
        <BookCard :book="book" :rank="showRank ? index + 1 : null" :heading-level="headingLevel">
          <template v-if="$slots.meta" #meta>
            <slot name="meta" :book="book" :index="index" />
          </template>
        </BookCard>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.carousel {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
}

.carousel__controls {
  display: flex;
  justify-content: flex-end;
  gap: var(--sp-2);
}

.carousel__button {
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  color: var(--garden-700);
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-pill);
  box-shadow: var(--shadow-xs);
  transition:
    background-color var(--dur-fast) var(--ease),
    color var(--dur-fast) var(--ease);
}

.carousel__button:hover:not([aria-disabled='true']) {
  background: var(--garden-50);
  color: var(--garden-800);
}

.carousel__button[aria-disabled='true'] {
  cursor: default;
  color: var(--text-muted);
  border-color: var(--border);
  box-shadow: none;
  opacity: 0.55;
}

.carousel__track {
  display: flex;
  gap: var(--sp-6);
  margin: 0;
  /* 순위 배지·그림자가 잘리지 않도록 안쪽 여백을 두고 바깥 여백으로 상쇄한다 */
  padding: var(--sp-3) var(--sp-2) var(--sp-4);
  margin-inline: calc(var(--sp-2) * -1);
  list-style: none;
  overflow-x: auto;
  overscroll-behavior-x: contain;
  scroll-snap-type: x mandatory;
  scroll-padding-inline: var(--sp-2);
  scrollbar-width: thin;
  scrollbar-color: var(--garden-200) transparent;
}

/*
 * 카드 폭은 고정이다. min-width:auto(기본값)면 줄바꿈하지 않는 저자명 같은 긴 내용이
 * 항목을 늘리므로 0 으로 풀고, 넘치는 글자는 카드 안에서 말줄임으로 자른다.
 */
.carousel__item {
  --carousel-item-width: clamp(140px, 38vw, 176px);
  flex: 0 0 var(--carousel-item-width);
  width: var(--carousel-item-width);
  min-width: 0;
  max-width: var(--carousel-item-width);
  display: flex;
  scroll-snap-align: start;
}

.carousel__item > * {
  flex: 1;
  min-width: 0;
}

@media (max-width: 480px) {
  .carousel__controls {
    display: none;
  }

  .carousel__track {
    gap: var(--sp-4);
  }
}
</style>
