<script setup>
/**
 * BookCardSkeleton — BookCard 자리표시자(aria-hidden). 로딩 알림은 부모의 aria-busy/role=status 가 한다.
 *
 * Props
 * - variant: 'grid'(세로 카드) | 'compact'(가로 한 줄) — BookCard 의 variant 와 맞춘다.
 */
import Skeleton from '@/components/common/Skeleton.vue'

defineProps({
  variant: { type: String, default: 'grid', validator: (v) => ['grid', 'compact'].includes(v) },
})
</script>

<template>
  <div class="card-skeleton" :class="`card-skeleton--${variant}`" aria-hidden="true">
    <div class="card-skeleton__cover">
      <Skeleton aspect="2 / 3" :radius="variant === 'compact' ? 'sm' : 'md'" />
    </div>
    <div class="card-skeleton__body">
      <Skeleton v-if="variant === 'grid'" variant="text" width="40%" height="0.75em" />
      <Skeleton variant="text" :lines="variant === 'grid' ? 2 : 1" />
      <Skeleton variant="text" width="55%" height="0.875em" />
    </div>
  </div>
</template>

<style scoped>
.card-skeleton {
  display: flex;
  min-width: 0;
}

.card-skeleton__body {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  min-width: 0;
}

.card-skeleton--grid {
  flex-direction: column;
  gap: var(--sp-3);
}

.card-skeleton--compact {
  align-items: center;
  gap: var(--sp-3);
  padding: var(--sp-2);
}

.card-skeleton--compact .card-skeleton__cover {
  width: 56px;
  flex-shrink: 0;
}

.card-skeleton--compact .card-skeleton__body {
  flex: 1;
}
</style>
