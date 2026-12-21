<script setup>
/**
 * AchievementVisual — 축하 모달의 그림(장식): 떨어지는 꽃잎 + 빛나는 원 + 랭크 이모지 또는 배지.
 * 전부 aria-hidden 이고, prefers-reduced-motion 이면 움직이지 않는다.
 *
 * Props
 * - rank: 'R1'~'R5' — 있으면 랭크 그림
 * - badge: badge code — rank 가 없을 때 배지 그림(BadgeIcon)
 */
import { computed } from 'vue'

import { getRank } from '@/utils/constants'
import BadgeIcon from '@/components/profile/BadgeIcon.vue'

const props = defineProps({
  rank: { type: String, default: '' },
  badge: { type: String, default: '' },
})

const rankInfo = computed(() => (props.rank ? getRank(props.rank) : null))
</script>

<template>
  <div class="visual" aria-hidden="true">
    <div class="visual__petals">
      <span v-for="i in 12" :key="i" class="visual__petal" :style="{ '--i': i }" />
    </div>
    <div class="visual__stage">
      <span class="visual__glow" />
      <span v-if="rankInfo" class="visual__rank" :style="{ '--rank-color': rankInfo.color }">
        {{ rankInfo.icon }}
      </span>
      <BadgeIcon v-else class="visual__badge" :badge="badge" size="xl" />
    </div>
  </div>
</template>

<style scoped>
.visual {
  display: flex;
  justify-content: center;
}

.visual__stage {
  position: relative;
  display: grid;
  place-items: center;
  width: 160px;
  height: 160px;
}

.visual__glow {
  position: absolute;
  inset: 0;
  background: radial-gradient(circle, var(--gold-soft) 0%, var(--garden-50) 55%, transparent 72%);
  border-radius: 50%;
  animation: visual-pulse 2.4s var(--ease) infinite;
}

.visual__rank {
  position: relative;
  display: grid;
  place-items: center;
  width: 120px;
  height: 120px;
  font-size: 64px;
  line-height: 1;
  background: var(--surface);
  border-radius: 50%;
  box-shadow:
    0 0 0 4px var(--rank-color),
    var(--shadow-md);
  animation: visual-pop 0.6s var(--ease) both;
}

.visual__badge {
  animation: visual-pop 0.6s var(--ease) both;
}

.visual__petals {
  position: absolute;
  inset: 0 0 auto;
  height: 240px;
  overflow: hidden;
  pointer-events: none;
}

.visual__petal {
  position: absolute;
  top: -12px;
  left: calc(var(--i) * 7.6%);
  width: 10px;
  height: 14px;
  background: var(--garden-200);
  border-radius: 80% 0 80% 0;
  opacity: 0;
  animation: visual-fall 3.2s linear calc(var(--i) * 0.18s) infinite;
}

.visual__petal:nth-child(3n) {
  background: var(--gold-soft);
}

.visual__petal:nth-child(3n + 1) {
  background: var(--warm-400);
}

@keyframes visual-fall {
  0% {
    opacity: 0;
    transform: translateY(0) rotate(0deg);
  }

  15% {
    opacity: 0.9;
  }

  100% {
    opacity: 0;
    transform: translateY(240px) rotate(240deg);
  }
}

@keyframes visual-pop {
  0% {
    opacity: 0;
    transform: scale(0.6);
  }

  70% {
    opacity: 1;
    transform: scale(1.08);
  }

  100% {
    transform: scale(1);
  }
}

@keyframes visual-pulse {
  0%,
  100% {
    transform: scale(0.94);
  }

  50% {
    transform: scale(1.04);
  }
}

@media (prefers-reduced-motion: reduce) {
  .visual__petals {
    display: none;
  }

  .visual__glow,
  .visual__rank,
  .visual__badge {
    animation: none;
  }
}
</style>
