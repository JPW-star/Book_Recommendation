<script setup>
/**
 * Pagination — 페이지 번호 내비게이션(<nav aria-label>). usePaginatedList({ mode: 'replace' }) 와 함께 쓴다.
 *
 * v-model: 현재 페이지(1부터)
 * Props: totalPages(필수), siblingCount(현재 페이지 양옆 개수, 기본 1), ariaLabel
 * Emits: update:modelValue, change(page)
 *
 * @example <Pagination v-model="page" :total-pages="list.totalPages.value" @change="list.goTo" />
 */
import { computed } from 'vue'

import AppIcon from './AppIcon.vue'

const page = defineModel({ type: Number, default: 1 })

const props = defineProps({
  totalPages: { type: Number, required: true },
  siblingCount: { type: Number, default: 1 },
  ariaLabel: { type: String, default: '페이지 탐색' },
})

const emit = defineEmits(['change'])

/** 예: [1, '…', 4, 5, 6, '…', 20] */
const items = computed(() => {
  const total = Math.max(1, props.totalPages)
  const current = Math.min(Math.max(1, page.value), total)
  const start = Math.max(2, current - props.siblingCount)
  const end = Math.min(total - 1, current + props.siblingCount)
  const result = [1]
  if (start > 2) result.push('start-ellipsis')
  for (let p = start; p <= end; p += 1) result.push(p)
  if (end < total - 1) result.push('end-ellipsis')
  if (total > 1) result.push(total)
  return result
})

function go(target) {
  const next = Math.min(Math.max(1, target), props.totalPages)
  if (next === page.value) return
  page.value = next
  emit('change', next)
}
</script>

<template>
  <nav v-if="totalPages > 1" class="pagination" :aria-label="ariaLabel">
    <button
      type="button"
      class="pagination__btn"
      :disabled="page <= 1"
      aria-label="이전 페이지"
      @click="go(page - 1)"
    >
      <AppIcon name="chevron-left" :size="18" />
    </button>
    <ul class="pagination__list list-reset">
      <li v-for="item in items" :key="item">
        <span v-if="typeof item === 'string'" class="pagination__ellipsis" aria-hidden="true"
          >…</span
        >
        <button
          v-else
          type="button"
          class="pagination__btn"
          :class="{ 'is-current': item === page }"
          :aria-current="item === page ? 'page' : undefined"
          :aria-label="`${item} 페이지`"
          @click="go(item)"
        >
          {{ item }}
        </button>
      </li>
    </ul>
    <button
      type="button"
      class="pagination__btn"
      :disabled="page >= totalPages"
      aria-label="다음 페이지"
      @click="go(page + 1)"
    >
      <AppIcon name="chevron-right" :size="18" />
    </button>
  </nav>
</template>

<style scoped>
.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--sp-1);
  margin-top: var(--sp-8);
}

.pagination__list {
  display: flex;
  align-items: center;
  gap: var(--sp-1);
}

.pagination__btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 40px;
  height: 40px;
  padding: 0 var(--sp-2);
  font-size: var(--fs-14);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--garden-700);
  border-radius: var(--radius-sm);
  transition: background-color var(--dur-fast) var(--ease);
}

.pagination__btn:hover:not(:disabled):not(.is-current) {
  background: var(--garden-50);
}

.pagination__btn:disabled {
  opacity: 0.4;
}

.pagination__btn.is-current {
  background: var(--garden-600);
  color: var(--text-inverse);
}

.pagination__ellipsis {
  display: inline-block;
  min-width: 24px;
  text-align: center;
  color: var(--text-muted);
}
</style>
