<script setup>
/**
 * Chip — 태그·필터 칩·상태 배지.
 *
 * Props
 * - as: 'span' | 'button' (to 가 있으면 RouterLink)
 * - to: RouteLocationRaw
 * - selected: 선택 상태(버튼이면 aria-pressed)
 * - tone: 'neutral' | 'garden' | 'warm' | 'gold' | 'danger' | 'info'
 * - size: 'sm' | 'md'
 * - removable: × 버튼 표시 → emits remove
 * - color: 임의의 CSS 색(랭크 색 등, 토큰 변수 문자열) — 글자/테두리에 사용
 *
 * Slots: default, icon
 * Emits: click, remove
 */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import AppIcon from './AppIcon.vue'

const props = defineProps({
  as: { type: String, default: 'span', validator: (v) => ['span', 'button'].includes(v) },
  to: { type: [String, Object], default: null },
  selected: { type: Boolean, default: false },
  tone: {
    type: String,
    default: 'neutral',
    validator: (v) => ['neutral', 'garden', 'warm', 'gold', 'danger', 'info'].includes(v),
  },
  size: { type: String, default: 'md', validator: (v) => ['sm', 'md'].includes(v) },
  removable: { type: Boolean, default: false },
  removeLabel: { type: String, default: '삭제' },
  color: { type: String, default: '' },
})

const emit = defineEmits(['click', 'remove'])

const tag = computed(() => (props.to ? RouterLink : props.as))
const isButton = computed(() => !props.to && props.as === 'button')
</script>

<template>
  <span class="chip-wrap">
    <component
      :is="tag"
      class="chip"
      :class="[
        `chip--${tone}`,
        `chip--${size}`,
        { 'chip--selected': selected, 'chip--interactive': to || isButton, 'chip--custom': color },
      ]"
      :style="color ? { '--chip-color': color } : undefined"
      :to="to || undefined"
      :type="isButton ? 'button' : undefined"
      :aria-pressed="isButton ? String(selected) : undefined"
      @click="emit('click', $event)"
    >
      <span v-if="$slots.icon" class="chip__icon" aria-hidden="true"><slot name="icon" /></span>
      <slot />
    </component>
    <button
      v-if="removable"
      type="button"
      class="chip__remove"
      :aria-label="removeLabel"
      @click="emit('remove')"
    >
      <AppIcon name="close" :size="14" />
    </button>
  </span>
</template>

<style scoped>
.chip-wrap {
  display: inline-flex;
  align-items: center;
  position: relative;
}

.chip {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  min-height: 32px;
  padding: 0 var(--sp-3);
  font-size: var(--fs-14);
  font-weight: 500;
  line-height: 1.2;
  white-space: nowrap;
  text-decoration: none;
  color: var(--garden-700);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-pill);
  transition:
    background-color var(--dur-fast) var(--ease),
    border-color var(--dur-fast) var(--ease),
    color var(--dur-fast) var(--ease);
}

.chip--sm {
  min-height: 24px;
  padding: 0 var(--sp-2);
  font-size: var(--fs-12);
}

.chip--garden {
  background: var(--garden-50);
  border-color: var(--garden-100);
  color: var(--garden-700);
}

.chip--warm {
  background: var(--warm-100);
  border-color: var(--warm-300);
  color: var(--garden-800);
}

.chip--gold {
  background: var(--gold-soft);
  border-color: var(--gold);
  color: var(--warning-text);
}

.chip--danger {
  background: var(--danger-soft);
  border-color: var(--danger);
  color: var(--danger-strong);
}

.chip--info {
  background: var(--info-soft);
  border-color: var(--info);
  color: var(--info);
}

.chip--custom {
  color: var(--chip-color);
  border-color: color-mix(in srgb, var(--chip-color) 35%, transparent);
  background: color-mix(in srgb, var(--chip-color) 8%, var(--surface));
}

.chip--interactive {
  cursor: pointer;
}

.chip--interactive:hover {
  border-color: var(--garden-400);
  background: var(--garden-50);
  color: var(--garden-800);
}

.chip--selected,
.chip--selected:hover {
  background: var(--garden-600);
  border-color: var(--garden-600);
  color: var(--text-inverse);
}

.chip__icon {
  display: inline-flex;
}

.chip-wrap:has(.chip__remove) .chip {
  padding-right: calc(var(--sp-3) + 20px);
}

.chip__remove {
  position: absolute;
  right: 6px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  color: inherit;
}

.chip__remove:hover {
  background: var(--warm-200);
}
</style>
