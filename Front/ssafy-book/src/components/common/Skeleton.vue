<script setup>
/**
 * Skeleton — 로딩 자리표시자(aria-hidden). 로딩 상태 알림은 부모가 aria-busy 나 Spinner 로 한다.
 *
 * Props
 * - variant: 'rect' | 'text' | 'circle'
 * - width / height: CSS 길이 (기본 100% × 1em(text) / 100%)
 * - lines: variant='text' 일 때 줄 수(마지막 줄은 60%)
 * - radius: 'sm' | 'md' | 'lg' | 'pill'
 * - aspect: CSS aspect-ratio (예: '2 / 3' — 책 표지)
 */
import { computed } from 'vue'

const props = defineProps({
  variant: {
    type: String,
    default: 'rect',
    validator: (v) => ['rect', 'text', 'circle'].includes(v),
  },
  width: { type: String, default: '' },
  height: { type: String, default: '' },
  lines: { type: Number, default: 1 },
  radius: { type: String, default: 'md' },
  aspect: { type: String, default: '' },
})

const style = computed(() => ({
  width: props.width || (props.variant === 'circle' ? props.height || '40px' : '100%'),
  height: props.height || (props.variant === 'text' ? '1em' : props.aspect ? 'auto' : '100%'),
  aspectRatio: props.aspect || (props.variant === 'circle' ? '1 / 1' : undefined),
  borderRadius: props.variant === 'circle' ? '50%' : `var(--radius-${props.radius})`,
}))
</script>

<template>
  <span v-if="variant === 'text' && lines > 1" class="skeleton-lines" aria-hidden="true">
    <span
      v-for="n in lines"
      :key="n"
      class="skeleton"
      :style="{ ...style, width: n === lines ? '60%' : style.width }"
    />
  </span>
  <span v-else class="skeleton" :style="style" aria-hidden="true" />
</template>

<style scoped>
.skeleton {
  display: block;
  background: linear-gradient(90deg, var(--warm-200) 25%, var(--warm-100) 50%, var(--warm-200) 75%);
  background-size: 200% 100%;
  animation: skeleton-shimmer 1.4s ease-in-out infinite;
}

.skeleton-lines {
  display: flex;
  flex-direction: column;
  gap: 0.5em;
  width: 100%;
}

@keyframes skeleton-shimmer {
  from {
    background-position: 200% 0;
  }

  to {
    background-position: -200% 0;
  }
}
</style>
