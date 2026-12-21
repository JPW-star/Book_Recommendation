<script setup>
/**
 * Spinner — 로딩 표시.
 *
 * Props
 * - size: 'sm'(16) | 'md'(24) | 'lg'(40)
 * - label: 스크린리더용 문구 (기본 '불러오는 중')
 * - decorative: true 면 role/label 없이 장식으로만(버튼 안 등 부모가 aria-busy 를 가질 때)
 * - centered: 블록으로 가운데 정렬(+ 위아래 여백)
 */
defineProps({
  size: { type: String, default: 'md', validator: (v) => ['sm', 'md', 'lg'].includes(v) },
  label: { type: String, default: '불러오는 중' },
  decorative: { type: Boolean, default: false },
  centered: { type: Boolean, default: false },
})
</script>

<template>
  <span
    class="spinner"
    :class="[`spinner--${size}`, { 'spinner--centered': centered }]"
    :role="decorative ? undefined : 'status'"
    :aria-hidden="decorative ? 'true' : undefined"
  >
    <span class="spinner__ring" aria-hidden="true" />
    <span v-if="!decorative" class="sr-only">{{ label }}</span>
  </span>
</template>

<style scoped>
.spinner {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.spinner--centered {
  display: flex;
  padding: var(--sp-8) 0;
}

.spinner__ring {
  width: var(--spinner-size);
  height: var(--spinner-size);
  border: var(--spinner-border) solid var(--garden-100);
  border-top-color: var(--garden-600);
  border-radius: 50%;
  animation: spinner-rotate 0.8s linear infinite;
}

.spinner--sm {
  --spinner-size: 16px;
  --spinner-border: 2px;
}

.spinner--md {
  --spinner-size: 24px;
  --spinner-border: 3px;
}

.spinner--lg {
  --spinner-size: 40px;
  --spinner-border: 4px;
}

@keyframes spinner-rotate {
  to {
    transform: rotate(360deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .spinner__ring {
    animation-duration: 2.4s !important;
    animation-iteration-count: infinite !important;
  }
}
</style>
