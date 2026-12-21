<script setup>
/**
 * StarRating — 별점 표시(소수 지원) / 입력(1~5, role=radiogroup).
 *
 * v-model: number | null (입력 모드)
 * Props
 * - modelValue: 표시할 값(0~max, 소수 가능 — 예: rating_avg 3.7)
 * - interactive: true 면 입력 모드(방향키·Home/End·클릭, 같은 별을 다시 누르면 해제(allowClear))
 * - max: 기본 5
 * - size: 'sm'(14) | 'md'(18) | 'lg'(28)
 * - showValue: 숫자 함께 표시(표시 모드) / count: '(12)' 처럼 평가 수 표시
 * - label: 접근 가능한 이름(기본 '별점')
 * - allowClear, disabled
 * Emits: update:modelValue(number|null), change(number|null)
 *
 * @example
 * <StarRating :model-value="book.rating_avg" :count="book.rating_count" show-value />
 * <StarRating v-model="myRating" interactive label="내 별점" />
 */
import { computed, nextTick, ref } from 'vue'

import { formatRating } from '@/utils/format'
import AppIcon from './AppIcon.vue'

const model = defineModel({ type: [Number, String], default: null })

const props = defineProps({
  interactive: { type: Boolean, default: false },
  max: { type: Number, default: 5 },
  size: { type: String, default: 'md', validator: (v) => ['sm', 'md', 'lg'].includes(v) },
  showValue: { type: Boolean, default: false },
  count: { type: Number, default: null },
  label: { type: String, default: '별점' },
  allowClear: { type: Boolean, default: true },
  disabled: { type: Boolean, default: false },
})

const emit = defineEmits(['change'])

const PX = { sm: 14, md: 18, lg: 28 }
const iconSize = computed(() => PX[props.size])

const value = computed(() => {
  const n = Number(model.value)
  return Number.isFinite(n) ? Math.min(Math.max(n, 0), props.max) : 0
})
const fillPercent = computed(() => (value.value / props.max) * 100)
const displayLabel = computed(() =>
  value.value > 0
    ? `${props.label} ${props.max}점 만점에 ${formatRating(value.value)}점`
    : `${props.label} 없음`,
)

/* ---------- 입력 모드 ---------- */
const hover = ref(0)
const buttons = ref([])
const selected = computed(() => Math.round(value.value))
const focusIndex = computed(() => Math.max(1, selected.value))

function commit(next) {
  if (props.disabled) return
  const result = next === null ? null : Math.min(Math.max(next, 1), props.max)
  if (result === model.value) return
  model.value = result
  emit('change', result)
}

function onClick(n) {
  commit(props.allowClear && n === selected.value ? null : n)
}

async function onKeydown(event) {
  const keys = {
    ArrowRight: selected.value + 1,
    ArrowUp: selected.value + 1,
    ArrowLeft: selected.value - 1,
    ArrowDown: selected.value - 1,
    Home: 1,
    End: props.max,
  }
  if (event.key in keys) {
    event.preventDefault()
    commit(Math.min(Math.max(keys[event.key], 1), props.max))
    await nextTick()
    buttons.value[focusIndex.value - 1]?.focus()
  } else if ((event.key === 'Backspace' || event.key === 'Delete') && props.allowClear) {
    event.preventDefault()
    commit(null)
  }
}
</script>

<template>
  <div
    v-if="interactive"
    class="stars stars--interactive"
    :class="`stars--${size}`"
    role="radiogroup"
    :aria-label="label"
    :aria-disabled="disabled ? 'true' : undefined"
    @mouseleave="hover = 0"
  >
    <button
      v-for="n in max"
      :key="n"
      ref="buttons"
      type="button"
      role="radio"
      class="stars__button"
      :class="{ 'is-on': n <= (hover || selected) }"
      :aria-checked="String(n === selected)"
      :aria-label="`${n}점`"
      :tabindex="n === focusIndex ? 0 : -1"
      :disabled="disabled"
      @click="onClick(n)"
      @mouseenter="hover = n"
      @keydown="onKeydown"
    >
      <AppIcon
        name="star"
        :size="iconSize"
        :filled="n <= (hover || selected)"
        :stroke-width="1.5"
      />
    </button>
    <span v-if="showValue" class="stars__value" aria-hidden="true">
      {{ selected ? `${selected}점` : '선택 안 함' }}
    </span>
  </div>

  <span v-else class="stars" :class="`stars--${size}`">
    <span class="stars__graphic" role="img" :aria-label="displayLabel">
      <span class="stars__row stars__row--empty" aria-hidden="true">
        <AppIcon v-for="n in max" :key="n" name="star" :size="iconSize" filled :stroke-width="0" />
      </span>
      <span
        class="stars__row stars__row--fill"
        :style="{ width: `${fillPercent}%` }"
        aria-hidden="true"
      >
        <AppIcon v-for="n in max" :key="n" name="star" :size="iconSize" filled :stroke-width="0" />
      </span>
    </span>
    <span v-if="showValue" class="stars__value" aria-hidden="true">{{ formatRating(value) }}</span>
    <span v-if="count !== null" class="stars__count">
      ({{ count }}<span class="sr-only">명 평가</span>)
    </span>
  </span>
</template>

<style scoped>
.stars {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  line-height: 1;
}

.stars__graphic {
  position: relative;
  display: inline-flex;
}

.stars__row {
  display: inline-flex;
  gap: 1px;
}

.stars__row--empty {
  color: var(--warm-300);
}

.stars__row--fill {
  position: absolute;
  inset: 0 auto 0 0;
  overflow: hidden;
  color: var(--gold);
}

.stars__value {
  margin-left: var(--sp-1);
  font-weight: 700;
  color: var(--text-strong);
  font-variant-numeric: tabular-nums;
}

.stars--sm .stars__value,
.stars--sm .stars__count {
  font-size: var(--fs-12);
}

.stars--md .stars__value,
.stars--md .stars__count {
  font-size: var(--fs-14);
}

.stars__count {
  color: var(--text-muted);
}

/* ---------- 입력 모드 ---------- */
.stars--interactive {
  gap: 2px;
}

.stars__button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 4px;
  color: var(--warm-400);
  border-radius: var(--radius-sm);
  transition:
    color var(--dur-fast) var(--ease),
    transform var(--dur-fast) var(--ease);
}

.stars__button.is-on {
  color: var(--gold);
}

.stars__button:hover:not(:disabled) {
  transform: scale(1.12);
}

.stars__button:disabled {
  opacity: 0.5;
}

.stars--interactive .stars__value {
  margin-left: var(--sp-2);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-muted);
}
</style>
