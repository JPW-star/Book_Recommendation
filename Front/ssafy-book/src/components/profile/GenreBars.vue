<script setup>
/**
 * GenreBars — 장르(카테고리) 분포 가로 막대. 상위 6개만 따로 보여 주고 나머지는 '기타'로 합친다.
 * 이름과 권수가 글자로 함께 보이므로 막대는 장식(aria-hidden)이다.
 * Props: items([{category: string | {name}, count}])
 */
import { computed } from 'vue'

import { formatNumber } from '@/utils/format'

const props = defineProps({
  items: { type: Array, default: () => [] },
})

const MAX_ROWS = 6

const rows = computed(() => {
  const normalized = props.items
    .map((item) => ({
      name:
        (typeof item?.category === 'object' ? item.category?.name : item?.category) || '분류 없음',
      count: Math.max(0, Math.floor(Number(item?.count) || 0)),
    }))
    .filter((row) => row.count > 0)
    .sort((a, b) => b.count - a.count)
  if (normalized.length <= MAX_ROWS) return normalized
  const head = normalized.slice(0, MAX_ROWS - 1)
  const rest = normalized.slice(MAX_ROWS - 1).reduce((sum, row) => sum + row.count, 0)
  return [...head, { name: '기타', count: rest, other: true }]
})

const max = computed(() => Math.max(0, ...rows.value.map((r) => r.count)))
const total = computed(() => rows.value.reduce((sum, r) => sum + r.count, 0))
</script>

<template>
  <figure class="genre-bars">
    <figcaption>
      <h3 class="genre-bars__title">장르 분포</h3>
      <p class="genre-bars__summary">
        <template v-if="total">책 {{ formatNumber(total) }}권을 장르별로 모았어요</template>
        <template v-else>아직 장르를 보여 줄 책이 없어요.</template>
      </p>
    </figcaption>

    <ul v-if="rows.length" class="genre-bars__list list-reset">
      <li v-for="row in rows" :key="row.name" class="genre-bars__row">
        <span class="genre-bars__name">{{ row.name }}</span>
        <span class="genre-bars__track" aria-hidden="true">
          <span
            class="genre-bars__fill"
            :class="{ 'is-other': row.other }"
            :style="{ width: `${(row.count / max) * 100}%` }"
          />
        </span>
        <span class="genre-bars__count">{{ formatNumber(row.count) }}권</span>
      </li>
    </ul>
  </figure>
</template>

<style scoped>
.genre-bars {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  margin: 0;
}

.genre-bars__title {
  margin: 0;
  font-family: var(--font-serif);
  font-size: var(--fs-18);
  color: var(--text-strong);
}

.genre-bars__summary {
  margin: var(--sp-1) 0 0;
  font-size: var(--fs-14);
  color: var(--text);
}

.genre-bars__list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
  margin: 0;
}

.genre-bars__row {
  display: grid;
  grid-template-columns: minmax(72px, 30%) 1fr auto;
  align-items: center;
  gap: var(--sp-3);
  font-size: var(--fs-14);
}

.genre-bars__name {
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  color: var(--text-strong);
}

.genre-bars__track {
  height: 12px;
}

.genre-bars__fill {
  display: block;
  height: 100%;
  min-width: 4px;
  background: var(--garden-500);
  border-radius: 0 4px 4px 0;
}

.genre-bars__fill.is-other {
  background: var(--warm-400);
}

.genre-bars__count {
  min-width: 3em;
  font-weight: 600;
  color: var(--text);
  text-align: right;
}
</style>
