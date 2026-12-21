<script setup>
/**
 * RatingDistribution — '독자 별점' 섹션: 평균, 참여 수, 5점→1점 막대(목록 + 텍스트 값, 막대는 장식).
 *
 * Props
 * - distribution: {"1": n, ..., "5": n}
 * - count: rating_count
 * - avg: rating_avg (소수 1자리)
 */
import { computed, useId } from 'vue'

import { formatNumber, formatRating } from '@/utils/format'
import StarRating from '@/components/common/StarRating.vue'
import { distributionRows } from './bookStats'

const props = defineProps({
  distribution: { type: Object, default: null },
  count: { type: Number, default: 0 },
  avg: { type: [Number, String], default: null },
})

const headingId = `dist-${useId()}`
const rows = computed(() => distributionRows(props.distribution))
</script>

<template>
  <section class="dist" :aria-labelledby="headingId">
    <h2 :id="headingId" class="dist__title">독자 별점</h2>

    <div v-if="count > 0" class="dist__body">
      <div class="dist__summary">
        <p class="dist__avg" aria-hidden="true">{{ formatRating(avg) }}</p>
        <StarRating :model-value="avg" label="평균 별점" />
        <p class="dist__count">{{ formatNumber(count) }}명 참여</p>
      </div>

      <ul class="dist__rows" aria-label="별점 분포">
        <li v-for="row in rows" :key="row.star" class="dist__row">
          <span class="dist__star">{{ row.star }}점</span>
          <span class="dist__track" aria-hidden="true">
            <span class="dist__fill" :style="{ width: `${row.percent}%` }" />
          </span>
          <span class="dist__value">
            {{ formatNumber(row.count) }}명<span class="sr-only">, {{ row.percent }}%</span>
          </span>
        </li>
      </ul>
    </div>

    <p v-else class="dist__empty">아직 별점이 없어요. 첫 별점을 남겨 보세요.</p>
  </section>
</template>

<style scoped>
.dist {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.dist__title {
  font-size: var(--fs-20);
  color: var(--text-strong);
}

.dist__body {
  display: flex;
  align-items: center;
  gap: var(--sp-6);
  padding: var(--sp-5);
  background: var(--surface-muted);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
}

.dist__summary {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-1);
  flex-shrink: 0;
}

.dist__avg {
  font-family: var(--font-serif);
  font-size: var(--fs-40);
  font-weight: 700;
  line-height: 1;
  color: var(--text-strong);
}

.dist__count {
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.dist__rows {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  margin: 0;
  padding: 0;
  list-style: none;
  min-width: 0;
}

.dist__row {
  display: grid;
  grid-template-columns: 32px minmax(0, 1fr) 56px;
  align-items: center;
  gap: var(--sp-2);
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.dist__track {
  height: 8px;
  background: var(--warm-200);
  border-radius: var(--radius-pill);
  overflow: hidden;
}

.dist__fill {
  display: block;
  height: 100%;
  background: var(--gold);
  border-radius: inherit;
  transition: width var(--dur) var(--ease);
}

.dist__value {
  text-align: right;
  font-variant-numeric: tabular-nums;
}

.dist__empty {
  color: var(--text-muted);
}

@media (max-width: 480px) {
  .dist__body {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
