<script setup>
/**
 * BookDetailHeader — 도서 상세 상단: 표지, 카테고리, 제목(h1)·부제, 서지 정보(dl), ISBN 복사, 별점 요약.
 *
 * Props
 * - book (필수): BookDetail
 *
 * Slots
 * - aside: 오른쪽(좁은 화면에서는 아래) 영역 — 서재 컨트롤(ShelfControl)
 */
import { computed } from 'vue'

import { useToast } from '@/composables/useToast'
import { formatDate } from '@/utils/format'
import BookCover from '@/components/common/BookCover.vue'
import Chip from '@/components/common/Chip.vue'
import BookRatingSummary from './BookRatingSummary.vue'

const props = defineProps({
  book: { type: Object, required: true },
})

const toast = useToast()

const categoryTo = computed(() =>
  props.book.category
    ? { name: 'books', query: { category: String(props.book.category.id) } }
    : null,
)

async function copyIsbn() {
  try {
    await navigator.clipboard.writeText(props.book.isbn13)
    toast.success('ISBN을 복사했어요.')
  } catch {
    toast.error('복사하지 못했어요. 번호를 직접 선택해 복사해 주세요.')
  }
}
</script>

<template>
  <header class="detail-head">
    <div class="detail-head__cover">
      <BookCover
        :src="book.cover"
        :title="book.title"
        :author="book.author"
        rounded="lg"
        eager
        decorative
      />
    </div>

    <div class="detail-head__info">
      <Chip
        v-if="categoryTo"
        :to="categoryTo"
        tone="garden"
        size="sm"
        class="detail-head__category"
      >
        {{ book.category.name }}
      </Chip>
      <h1 class="detail-head__title">{{ book.title }}</h1>
      <p v-if="book.subtitle" class="detail-head__subtitle">{{ book.subtitle }}</p>

      <dl class="detail-head__meta">
        <div class="detail-head__meta-row">
          <dt>저자</dt>
          <dd>{{ book.author || '정보 없음' }}</dd>
        </div>
        <div v-if="book.publisher" class="detail-head__meta-row">
          <dt>출판사</dt>
          <dd>{{ book.publisher }}</dd>
        </div>
        <div v-if="book.pubdate" class="detail-head__meta-row">
          <dt>출간일</dt>
          <dd>
            <time :datetime="book.pubdate">{{ formatDate(book.pubdate) }}</time>
          </dd>
        </div>
        <div v-if="book.isbn13" class="detail-head__meta-row">
          <dt>ISBN</dt>
          <dd class="detail-head__isbn">
            <span class="detail-head__isbn-value">{{ book.isbn13 }}</span>
            <button
              type="button"
              class="detail-head__copy"
              :aria-label="`ISBN ${book.isbn13} 복사`"
              @click="copyIsbn"
            >
              복사
            </button>
          </dd>
        </div>
      </dl>

      <BookRatingSummary :book="book" />
    </div>

    <div v-if="$slots.aside" class="detail-head__aside">
      <slot name="aside" />
    </div>
  </header>
</template>

<style scoped>
.detail-head {
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr) 320px;
  grid-template-areas: 'cover info aside';
  gap: var(--sp-8);
  align-items: start;
}

.detail-head__cover {
  grid-area: cover;
}

.detail-head__info {
  grid-area: info;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--sp-3);
  min-width: 0;
}

.detail-head__aside {
  grid-area: aside;
}

.detail-head__title {
  font-family: var(--font-serif);
  font-size: var(--fs-32);
  line-height: 1.35;
  color: var(--text-strong);
  word-break: keep-all;
  overflow-wrap: anywhere;
}

.detail-head__subtitle {
  margin-top: calc(var(--sp-2) * -1);
  font-size: var(--fs-18);
  color: var(--text-muted);
}

.detail-head__meta {
  display: grid;
  gap: var(--sp-2);
  margin: var(--sp-2) 0 0;
  font-size: var(--fs-14);
}

.detail-head__meta-row {
  display: grid;
  grid-template-columns: 56px minmax(0, 1fr);
  gap: var(--sp-3);
}

.detail-head__meta dt {
  font-weight: 600;
  color: var(--text-muted);
}

.detail-head__meta dd {
  margin: 0;
  color: var(--text);
  overflow-wrap: anywhere;
}

.detail-head__isbn {
  display: flex;
  align-items: center;
  gap: var(--sp-2);
}

.detail-head__isbn-value {
  font-variant-numeric: tabular-nums;
}

.detail-head__copy {
  padding: 2px var(--sp-2);
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--garden-700);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-pill);
  transition: background-color var(--dur-fast) var(--ease);
}

.detail-head__copy:hover {
  background: var(--garden-50);
}

@media (max-width: 1024px) {
  .detail-head {
    grid-template-columns: 200px minmax(0, 1fr);
    grid-template-areas:
      'cover info'
      'aside aside';
    gap: var(--sp-6);
  }
}

@media (max-width: 768px) {
  .detail-head {
    grid-template-columns: minmax(0, 1fr);
    grid-template-areas:
      'cover'
      'info'
      'aside';
  }

  .detail-head__cover {
    width: 160px;
    justify-self: center;
  }

  .detail-head__title {
    font-size: var(--fs-24);
  }
}
</style>
