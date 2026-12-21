<script setup>
/**
 * ThreadLikeButton — 좋아요 토글 버튼(aria-pressed). 상태 변경은 부모(useThreadLike)가 한다.
 *
 * 접근 가능한 이름은 '좋아요 N개'로 고정하고(눌림 상태는 aria-pressed 가 알린다), 화면 글자는 보조기기에서 숨긴다.
 *
 * Props: liked, count, busy(요청 중 — 다시 누르지 못하게 aria-disabled)
 * Emits: toggle
 */
import { computed } from 'vue'

import AppIcon from '@/components/common/AppIcon.vue'
import { formatNumber } from '@/utils/format'

const props = defineProps({
  liked: { type: Boolean, default: false },
  count: { type: Number, default: 0 },
  busy: { type: Boolean, default: false },
})

const emit = defineEmits(['toggle'])

const label = computed(() => `좋아요 ${formatNumber(props.count)}개`)

function onClick() {
  if (!props.busy) emit('toggle')
}
</script>

<template>
  <button
    type="button"
    class="like-button"
    :class="{ 'is-liked': liked }"
    :aria-label="label"
    :aria-pressed="String(liked)"
    :aria-disabled="busy ? 'true' : undefined"
    @click="onClick"
  >
    <AppIcon name="heart" :size="20" :filled="liked" />
    <span aria-hidden="true">좋아요</span>
    <span class="like-button__count" aria-hidden="true">{{ formatNumber(count) }}</span>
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
