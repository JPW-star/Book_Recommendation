<script setup>
/**
 * RankProgress — 현재 랭크 → 다음 랭크까지의 평판 진행 막대(role=progressbar).
 * Props: rank('R1'~'R5'), reputation(점수)
 */
import { computed } from 'vue'

import { formatNumber } from '@/utils/format'
import { getRankProgress } from './rankProgress'

const props = defineProps({
  rank: { type: String, default: 'R1' },
  reputation: { type: Number, default: 0 },
})

const progress = computed(() => getRankProgress(props.rank, props.reputation))
const text = computed(() => {
  const { isMax, current, next, remaining } = progress.value
  return isMax
    ? `최고 랭크 '${current.label}'에 도달했어요`
    : `다음 랭크 '${next.label}'까지 ${formatNumber(remaining)}점`
})
</script>

<template>
  <div class="rank-progress" :style="{ '--rank-color': progress.current.color }">
    <div class="rank-progress__labels" aria-hidden="true">
      <span>{{ progress.current.icon }} {{ progress.current.label }}</span>
      <span v-if="progress.next">{{ progress.next.icon }} {{ progress.next.label }}</span>
    </div>
    <div
      class="rank-progress__track"
      role="progressbar"
      aria-label="다음 랭크까지 진행도"
      aria-valuemin="0"
      aria-valuemax="100"
      :aria-valuenow="progress.percent"
      :aria-valuetext="`${progress.percent}% · ${text}`"
    >
      <div class="rank-progress__fill" :style="{ width: `${progress.percent}%` }" />
    </div>
    <p class="rank-progress__text">
      <strong>{{ formatNumber(progress.points) }}점</strong>
      <span aria-hidden="true"> · </span>{{ text }}
    </p>
  </div>
</template>

<style scoped>
.rank-progress {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
}

.rank-progress__labels {
  display: flex;
  justify-content: space-between;
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--text-muted);
}

.rank-progress__track {
  height: 10px;
  overflow: hidden;
  background: var(--warm-200);
  border-radius: var(--radius-pill);
}

.rank-progress__fill {
  height: 100%;
  min-width: 4px;
  background: linear-gradient(90deg, var(--garden-400), var(--garden-600));
  border-radius: var(--radius-pill);
  transition: width var(--dur) var(--ease);
}

.rank-progress__text {
  margin: 0;
  font-size: var(--fs-14);
  color: var(--text);
}

.rank-progress__text strong {
  color: var(--rank-color);
}

@media (prefers-reduced-motion: reduce) {
  .rank-progress__fill {
    transition: none;
  }
}
</style>
