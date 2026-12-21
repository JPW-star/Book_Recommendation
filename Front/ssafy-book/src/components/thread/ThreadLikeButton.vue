<script setup>
/**
 * ThreadLikeButton — 좋아요 토글 버튼(aria-pressed). 상태 변경은 부모(useThreadLike)가 한다.
 *
 * Props: liked, count, busy(요청 중 — 다시 누르지 못하게 aria-disabled)
 * Emits: toggle
 */
import AppIcon from '@/components/common/AppIcon.vue'
import { formatNumber } from '@/utils/format'

const props = defineProps({
  liked: { type: Boolean, default: false },
  count: { type: Number, default: 0 },
  busy: { type: Boolean, default: false },
})

const emit = defineEmits(['toggle'])

function onClick() {
  if (!props.busy) emit('toggle')
}
</script>

<template>
  <button
    type="button"
    class="like-button"
    :class="{ 'is-liked': liked }"
    :aria-pressed="String(liked)"
    :aria-disabled="busy ? 'true' : undefined"
    @click="onClick"
  >
    <AppIcon name="heart" :size="20" :filled="liked" />
    <span>좋아요</span>
    <span class="like-button__count" aria-live="polite">
      <span class="sr-only">, </span>{{ formatNumber(count) }}<span class="sr-only">개</span>
    </span>
  </button>
</template>

<style scoped>
.like-button {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-2);
  min-height: 44px;
  padding: 0 var(--sp-5);
  font-weight: 600;
  color: var(--text);
  background: var(--surface);
  border: 1.5px solid var(--border-strong);
  border-radius: var(--radius-pill);
  transition:
    color var(--dur-fast) var(--ease),
    background-color var(--dur-fast) var(--ease),
    border-color var(--dur-fast) var(--ease),
    transform var(--dur-fast) var(--ease);
}

.like-button:hover {
  color: var(--rank-r4);
  border-color: var(--rank-r4);
}

.like-button:active {
  transform: scale(0.97);
}

.like-button.is-liked {
  color: var(--rank-r4);
  background: color-mix(in srgb, var(--rank-r4) 8%, var(--surface));
  border-color: var(--rank-r4);
}

.like-button.is-liked :deep(.app-icon) {
  animation: like-pop var(--dur) var(--ease);
}

.like-button[aria-disabled='true'] {
  cursor: progress;
}

.like-button__count {
  font-variant-numeric: tabular-nums;
}

@keyframes like-pop {
  50% {
    transform: scale(1.25);
  }
}
</style>
