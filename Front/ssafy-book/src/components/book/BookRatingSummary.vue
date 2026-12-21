<script setup>
/**
 * BookRatingSummary — 독자 별점(rating_avg/rating_count)과 알라딘 평점(customer_review_rank 0~10 → 5점 환산),
 * 기록·서재 수를 한 줄로 보여 준다.
 *
 * Props
 * - book (필수): BookDetail
 */
import { computed } from 'vue'

import { formatNumber } from '@/utils/format'
import AppIcon from '@/components/common/AppIcon.vue'
import StarRating from '@/components/common/StarRating.vue'

const props = defineProps({
  book: { type: Object, required: true },
})

const ratingCount = computed(() => Number(props.book.rating_count) || 0)
const aladin = computed(() => Number(props.book.customer_review_rank) || 0)
</script>

<template>
  <div class="rating-summary">
    <div class="rating-summary__item">
      <span class="rating-summary__label">독자 별점</span>
      <StarRating
        v-if="ratingCount > 0"
        :model-value="book.rating_avg"
        :count="ratingCount"
        label="독자 별점"
        show-value
      />
      <span v-else class="rating-summary__empty">아직 없어요</span>
    </div>

    <div v-if="aladin > 0" class="rating-summary__item">
      <span class="rating-summary__label">알라딘 평점</span>
      <StarRating :model-value="aladin / 2" label="알라딘 평점" show-value />
      <span class="rating-summary__raw">({{ aladin }}/10)</span>
    </div>

    <ul class="rating-summary__stats">
      <li>
        <AppIcon name="comment" :size="16" />
        기록 {{ formatNumber(book.threads_count) }}개
      </li>
      <li>
        <AppIcon name="bookmark" :size="16" />
        {{ formatNumber(book.shelf_count) }}명의 서재에 담김
      </li>
    </ul>
  </div>
</template>

<style scoped>
.rating-summary {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-3) var(--sp-6);
  width: 100%;
  margin-top: var(--sp-2);
  padding-top: var(--sp-4);
  border-top: 1px solid var(--border);
}

.rating-summary__item {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-2);
}

.rating-summary__label {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-muted);
}

.rating-summary__empty,
.rating-summary__raw {
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.rating-summary__stats {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-4);
  margin: 0;
  padding: 0;
  list-style: none;
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.rating-summary__stats li {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
}
</style>
