<script setup>
/**
 * CategoryFilter — 카테고리 필터 칩(토글 버튼 그룹, aria-pressed). '전체' 칩은 필터 해제.
 * 좁은 화면에서는 한 줄 가로 스크롤.
 *
 * v-model: 선택된 카테고리 id (없으면 null)
 * Props: categories([CategoryOut]), loading, error(있으면 다시 시도 버튼)
 * Emits: update:modelValue, retry
 */
import { formatNumber } from '@/utils/format'
import Chip from '@/components/common/Chip.vue'
import Skeleton from '@/components/common/Skeleton.vue'

const model = defineModel({ type: Number, default: null })

defineProps({
  categories: { type: Array, required: true },
  loading: { type: Boolean, default: false },
  error: { type: Object, default: null },
})

const emit = defineEmits(['retry'])

function select(id) {
  if (model.value === id) return
  model.value = id
}
</script>

<template>
  <div class="category-filter">
    <div v-if="loading && !categories.length" class="category-filter__list" aria-hidden="true">
      <Skeleton v-for="n in 8" :key="n" width="84px" height="32px" radius="pill" />
    </div>
    <p v-else-if="error && !categories.length" class="category-filter__error" role="alert">
      카테고리를 불러오지 못했어요.
      <button type="button" class="category-filter__retry" @click="emit('retry')">다시 시도</button>
    </p>
    <div v-else class="category-filter__list" role="group" aria-label="카테고리">
      <Chip as="button" :selected="!model" @click="select(null)">전체</Chip>
      <Chip
        v-for="category in categories"
        :key="category.id"
        as="button"
        :selected="model === category.id"
        @click="select(category.id)"
      >
        {{ category.name }}
        <span v-if="category.book_count" class="category-filter__count">
          {{ formatNumber(category.book_count, { compact: true }) }}<span class="sr-only">권</span>
        </span>
      </Chip>
    </div>
  </div>
</template>

<style scoped>
.category-filter__list {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-2);
}

.category-filter__count {
  font-size: var(--fs-12);
  font-weight: 400;
  opacity: 0.85;
  font-variant-numeric: tabular-nums;
}

.category-filter__error {
  display: flex;
  align-items: center;
  gap: var(--sp-2);
  font-size: var(--fs-14);
  color: var(--danger-strong);
}

.category-filter__retry {
  font-weight: 600;
  color: var(--garden-700);
  text-decoration: underline;
  text-underline-offset: 3px;
}

@media (max-width: 768px) {
  .category-filter__list {
    flex-wrap: nowrap;
    margin-inline: calc(var(--sp-4) * -1);
    padding: var(--sp-1) var(--sp-4);
    overflow-x: auto;
    scrollbar-width: none;
  }

  .category-filter__list > * {
    flex-shrink: 0;
  }
}
</style>
