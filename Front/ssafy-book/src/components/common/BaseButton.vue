<script setup>
/**
 * BaseButton — 모든 버튼/버튼 모양 링크.
 *
 * Props
 * - variant: 'primary' | 'secondary' | 'ghost' | 'danger' | 'subtle'  (기본 primary)
 * - size: 'sm' | 'md' | 'lg'
 * - to: RouteLocationRaw → <RouterLink> 로 렌더 / href: 외부 링크 → <a>
 * - type: 'button' | 'submit' | 'reset' (button 일 때만)
 * - loading: 스피너 표시 + 비활성 + aria-busy
 * - disabled
 * - block: 가로 100%
 * - iconOnly: 아이콘만 있는 정사각 버튼. 반드시 aria-label 을 함께 넘긴다(개발 모드에서 경고).
 *
 * Slots: default(라벨), icon(앞 아이콘), icon-right(뒤 아이콘)
 * Emits: click (MouseEvent) — 비활성/로딩 중에는 내보내지 않는다.
 *
 * @example
 * <BaseButton variant="secondary" :to="{ name: 'books' }">도서 보기</BaseButton>
 * <BaseButton icon-only aria-label="닫기" variant="ghost"><AppIcon name="close" /></BaseButton>
 */
import { computed, useAttrs } from 'vue'
import { RouterLink } from 'vue-router'

import Spinner from './Spinner.vue'

defineOptions({ inheritAttrs: false })

const props = defineProps({
  variant: {
    type: String,
    default: 'primary',
    validator: (v) => ['primary', 'secondary', 'ghost', 'danger', 'subtle'].includes(v),
  },
  size: { type: String, default: 'md', validator: (v) => ['sm', 'md', 'lg'].includes(v) },
  to: { type: [String, Object], default: null },
  href: { type: String, default: null },
  type: { type: String, default: 'button' },
  loading: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
  block: { type: Boolean, default: false },
  iconOnly: { type: Boolean, default: false },
})

const emit = defineEmits(['click'])
const attrs = useAttrs()

const inactive = computed(() => props.disabled || props.loading)

const tag = computed(() => {
  if (props.to && !inactive.value) return RouterLink
  if (props.href && !inactive.value) return 'a'
  if (props.to || props.href) return 'a' // 비활성 링크: href 없는 <a aria-disabled>
  return 'button'
})

const isButton = computed(() => tag.value === 'button')

if (import.meta.env.DEV && props.iconOnly && !attrs['aria-label'] && !attrs['aria-labelledby']) {
  console.warn('[BaseButton] iconOnly 버튼에는 aria-label 이 필요합니다.')
}

const bindings = computed(() => {
  const base = {
    ...attrs,
    class: [
      'btn',
      `btn--${props.variant}`,
      `btn--${props.size}`,
      {
        'btn--block': props.block,
        'btn--icon-only': props.iconOnly,
        'is-loading': props.loading,
        'is-disabled': inactive.value,
      },
      attrs.class,
    ],
    'aria-busy': props.loading ? 'true' : undefined,
  }
  if (isButton.value) {
    return { ...base, type: props.type, disabled: inactive.value }
  }
  if (inactive.value) {
    return { ...base, 'aria-disabled': 'true', role: 'link', tabindex: '-1' }
  }
  if (props.to) return { ...base, to: props.to }
  const external = /^https?:\/\//.test(props.href)
  return {
    ...base,
    href: props.href,
    ...(external ? { target: '_blank', rel: 'noopener noreferrer' } : {}),
  }
})

function onClick(event) {
  if (inactive.value) {
    event.preventDefault()
    return
  }
  emit('click', event)
}
</script>

<template>
  <component :is="tag" v-bind="bindings" @click="onClick">
    <Spinner v-if="loading" class="btn__spinner" size="sm" decorative />
    <span v-if="$slots.icon && !loading" class="btn__icon"><slot name="icon" /></span>
    <span
      v-if="$slots.default"
      class="btn__label"
      :class="{ 'btn__label--hidden': loading && iconOnly }"
    >
      <slot />
    </span>
    <span v-if="$slots['icon-right']" class="btn__icon"><slot name="icon-right" /></span>
  </component>
</template>

<style scoped>
.btn {
  --btn-h: 44px;
  --btn-px: var(--sp-5);
  --btn-fs: var(--fs-16);

  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--sp-2);
  min-height: var(--btn-h);
  padding: 0 var(--btn-px);
  font-size: var(--btn-fs);
  font-weight: 600;
  line-height: 1.2;
  text-decoration: none;
  white-space: nowrap;
  border: 1.5px solid transparent;
  border-radius: var(--radius-md);
  cursor: pointer;
  user-select: none;
  transition:
    background-color var(--dur-fast) var(--ease),
    border-color var(--dur-fast) var(--ease),
    color var(--dur-fast) var(--ease),
    box-shadow var(--dur-fast) var(--ease),
    transform var(--dur-fast) var(--ease);
}

.btn:active:not(.is-disabled) {
  transform: translateY(1px);
}

.btn--sm {
  --btn-h: 36px;
  --btn-px: var(--sp-3);
  --btn-fs: var(--fs-14);

  border-radius: var(--radius-sm);
}

.btn--lg {
  --btn-h: 52px;
  --btn-px: var(--sp-6);
  --btn-fs: var(--fs-18);
}

.btn--block {
  display: flex;
  width: 100%;
}

.btn--icon-only {
  width: var(--btn-h);
  padding: 0;
}

/* ---------- Variants ---------- */
.btn--primary {
  background: var(--garden-600);
  color: var(--text-inverse);
  box-shadow: var(--shadow-xs);
}

.btn--primary:hover:not(.is-disabled) {
  background: var(--garden-700);
  color: var(--text-inverse);
  box-shadow: var(--shadow-sm);
}

.btn--secondary {
  background: var(--surface);
  color: var(--garden-700);
  border-color: var(--border-strong);
}

.btn--secondary:hover:not(.is-disabled) {
  background: var(--garden-50);
  color: var(--garden-800);
  border-color: var(--garden-500);
}

.btn--ghost {
  background: transparent;
  color: var(--garden-700);
}

.btn--ghost:hover:not(.is-disabled) {
  background: var(--garden-50);
  color: var(--garden-800);
}

.btn--subtle {
  background: var(--warm-100);
  color: var(--garden-700);
}

.btn--subtle:hover:not(.is-disabled) {
  background: var(--garden-100);
  color: var(--garden-800);
}

.btn--danger {
  background: var(--danger);
  color: var(--text-inverse);
}

.btn--danger:hover:not(.is-disabled) {
  background: var(--danger-strong);
  color: var(--text-inverse);
}

/* ---------- States ---------- */
.btn.is-disabled {
  opacity: 0.55;
  cursor: not-allowed;
  box-shadow: none;
}

.btn.is-loading {
  cursor: progress;
  opacity: 0.8;
}

.btn__icon {
  display: inline-flex;
  align-items: center;
}

.btn__label {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-2);
}

.btn__label--hidden {
  visibility: hidden;
  position: absolute;
}

.btn--primary .btn__spinner :deep(.spinner__ring),
.btn--danger .btn__spinner :deep(.spinner__ring) {
  border-color: rgba(255, 255, 255, 0.35);
  border-top-color: var(--text-inverse);
}
</style>
