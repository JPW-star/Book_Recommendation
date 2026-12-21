<script setup>
/**
 * ChoiceChips — 하나만 고르는 선택지(라디오 그룹)를 칩/세그먼트 모양으로 그린다.
 * 실제 <input type="radio"> 를 쓰므로 방향키 이동·스크린리더 안내가 기본 동작 그대로다.
 *
 * v-model: 선택된 value
 * Props
 * - legend (필수), name (필수: 라디오 그룹 이름)
 * - options (필수): [{ value, label }]
 * - variant: 'chips'(줄바꿈되는 칩) | 'segmented'(가로 균등 분할)
 * - collapsedCount: 0 이면 모두 표시, N 이면 처음 N개만 보이고 '더 보기'(선택된 값이 뒤에 있으면 펼친 상태로 시작)
 * - error, required, disabled
 */
import { computed, ref, useId } from 'vue'

import AppIcon from '@/components/common/AppIcon.vue'

const model = defineModel({ type: [String, Number, null], default: null })

const props = defineProps({
  legend: { type: String, required: true },
  name: { type: String, required: true },
  options: { type: Array, required: true },
  variant: { type: String, default: 'chips', validator: (v) => ['chips', 'segmented'].includes(v) },
  collapsedCount: { type: Number, default: 0 },
  error: { type: String, default: '' },
  required: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
})

const uid = useId()
const errorId = `${uid}-error`
const listId = `${uid}-options`

const expanded = ref(false)
const collapsible = computed(
  () => props.collapsedCount > 0 && props.options.length > props.collapsedCount,
)
const selectedIndex = computed(() => props.options.findIndex((o) => o.value === model.value))
const visible = computed(() => {
  if (!collapsible.value || expanded.value || selectedIndex.value >= props.collapsedCount) {
    return props.options
  }
  return props.options.slice(0, props.collapsedCount)
})
</script>

<template>
  <fieldset
    class="choice"
    :class="{ 'choice--invalid': error }"
    :aria-describedby="error ? errorId : undefined"
    :aria-invalid="error ? 'true' : undefined"
    :disabled="disabled"
  >
    <legend class="choice__legend">
      {{ legend }}
      <span v-if="required" class="choice__required" aria-hidden="true">*</span>
    </legend>
    <div :id="listId" class="choice__options" :class="`choice__options--${variant}`">
      <label
        v-for="option in visible"
        :key="option.value"
        class="choice__option"
        :class="{ 'is-selected': model === option.value }"
      >
        <input
          v-model="model"
          class="choice__input"
          type="radio"
          :name="name"
          :value="option.value"
          :required="required"
        />
        <AppIcon v-if="model === option.value" name="check" :size="14" :stroke-width="3" />
        <span>{{ option.label }}</span>
      </label>
    </div>
    <button
      v-if="collapsible && selectedIndex < collapsedCount"
      type="button"
      class="choice__toggle"
      :aria-expanded="String(expanded)"
      :aria-controls="listId"
      @click="expanded = !expanded"
    >
      {{ expanded ? '간단히 보기' : `${options.length - collapsedCount}개 더 보기` }}
      <AppIcon :name="expanded ? 'chevron-up' : 'chevron-down'" :size="16" />
    </button>
    <p v-if="error" :id="errorId" class="choice__error" role="alert">{{ error }}</p>
  </fieldset>
</template>

<style scoped>
.choice {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.choice__legend {
  margin-bottom: var(--sp-3);
  padding: 0;
  font-weight: 700;
  color: var(--text-strong);
}

.choice__required {
  color: var(--danger-strong);
}

.choice__options {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-2);
}

.choice__option {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--sp-1);
  min-height: 40px;
  padding: 0 var(--sp-4);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text);
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-pill);
  cursor: pointer;
  user-select: none;
  transition:
    color var(--dur-fast) var(--ease),
    background-color var(--dur-fast) var(--ease),
    border-color var(--dur-fast) var(--ease);
}

.choice__option:hover {
  border-color: var(--border-strong);
  background: var(--garden-50);
}

.choice__option.is-selected {
  color: var(--text-inverse);
  background: var(--garden-600);
  border-color: var(--garden-600);
}

.choice__option:has(.choice__input:focus-visible) {
  box-shadow: var(--focus-ring);
}

.choice__input {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  margin: 0;
  opacity: 0;
  cursor: inherit;
}

.choice__input:focus-visible {
  box-shadow: none;
}

.choice__options--segmented {
  display: grid;
  grid-auto-columns: 1fr;
  grid-auto-flow: column;
  gap: 0;
  padding: var(--sp-1);
  background: var(--warm-100);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
}

.choice__options--segmented .choice__option {
  padding: 0 var(--sp-2);
  text-align: center;
  white-space: nowrap;
  background: transparent;
  border-color: transparent;
  border-radius: var(--radius-sm);
}

.choice__options--segmented .choice__option:hover {
  background: var(--surface);
}

.choice__options--segmented .choice__option.is-selected {
  background: var(--garden-600);
  box-shadow: var(--shadow-xs);
}

.choice:disabled .choice__option {
  cursor: not-allowed;
  opacity: 0.6;
}

.choice__toggle {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  margin-top: var(--sp-2);
  padding: var(--sp-1) var(--sp-2);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-600);
  border-radius: var(--radius-sm);
}

.choice__toggle:hover {
  background: var(--garden-50);
}

.choice__error {
  margin-top: var(--sp-2);
  font-size: var(--fs-14);
  color: var(--danger-strong);
}

@media (max-width: 768px) {
  .choice__options--segmented {
    grid-auto-flow: row;
    grid-template-columns: repeat(auto-fit, minmax(96px, 1fr));
  }
}
</style>
