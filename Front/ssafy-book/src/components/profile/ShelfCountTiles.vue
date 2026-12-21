<script setup>
/**
 * ShelfCountTiles — 서재 상태별 권수 타일(읽고 싶은 / 읽는 중 / 다 읽음).
 * Props: counts({WISH, READING, READ})
 */
import { computed } from 'vue'

import { SHELF_STATUS_OPTIONS } from '@/utils/constants'
import { formatNumber } from '@/utils/format'

const props = defineProps({
  counts: { type: Object, default: () => ({}) },
})

const tiles = computed(() =>
  SHELF_STATUS_OPTIONS.map((s) => ({ ...s, count: Number(props.counts?.[s.value]) || 0 })),
)
</script>

<template>
  <section class="shelf-tiles" aria-labelledby="shelf-tiles-title">
    <h3 id="shelf-tiles-title" class="shelf-tiles__title">서재 현황</h3>
    <ul class="shelf-tiles__list list-reset">
      <li v-for="tile in tiles" :key="tile.value" class="shelf-tiles__tile">
        <span class="shelf-tiles__icon" aria-hidden="true">{{ tile.icon }}</span>
        <span class="shelf-tiles__label">{{ tile.label }}</span>
        <span class="shelf-tiles__count">{{ formatNumber(tile.count) }}<small>권</small></span>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.shelf-tiles {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.shelf-tiles__title {
  margin: 0;
  font-family: var(--font-serif);
  font-size: var(--fs-18);
  color: var(--text-strong);
}

.shelf-tiles__list {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--sp-3);
  margin: 0;
}

.shelf-tiles__tile {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-1);
  padding: var(--sp-4) var(--sp-2);
  background: var(--warm-100);
  border-radius: var(--radius-md);
}

.shelf-tiles__icon {
  font-size: var(--fs-24);
}

.shelf-tiles__label {
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.shelf-tiles__count {
  font-size: var(--fs-24);
  font-weight: 700;
  color: var(--text-strong);
}

.shelf-tiles__count small {
  margin-left: 2px;
  font-size: var(--fs-14);
  font-weight: 500;
  color: var(--text);
}
</style>
