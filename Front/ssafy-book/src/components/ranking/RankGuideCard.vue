<script setup>
/**
 * RankGuideCard — 랭크 단계(씨앗 → 꽃)와 점수 얻는 방법 안내. 값은 명세 §2 점수 규칙과 같다.
 */
import { RANKS, RANK_ORDER } from '@/utils/constants'
import { formatNumber } from '@/utils/format'

const ranks = RANK_ORDER.map((code) => RANKS[code])

const RULES = [
  { icon: '✍️', label: '독서 기록 작성', points: 10 },
  { icon: '📅', label: '하루 첫 출석', points: 5 },
  { icon: '💬', label: '댓글 작성', points: 3 },
  { icon: '💚', label: '내 기록이 공감을 받으면', points: 1 },
]
</script>

<template>
  <section class="guide card" aria-labelledby="rank-guide-title">
    <h2 id="rank-guide-title" class="guide__title">랭크 안내</h2>

    <ol class="guide__ranks list-reset">
      <li
        v-for="rank in ranks"
        :key="rank.code"
        class="guide__rank"
        :style="{ '--rank-color': rank.color }"
      >
        <span class="guide__rank-icon" aria-hidden="true">{{ rank.icon }}</span>
        <span class="guide__rank-label">{{ rank.label }}</span>
        <span class="guide__rank-points">{{ formatNumber(rank.minPoints) }}점부터</span>
      </li>
    </ol>

    <h3 class="guide__subtitle">점수 얻는 법</h3>
    <ul class="guide__rules list-reset">
      <li v-for="rule in RULES" :key="rule.label" class="guide__rule">
        <span aria-hidden="true">{{ rule.icon }}</span>
        <span class="guide__rule-label">{{ rule.label }}</span>
        <span class="guide__rule-points">+{{ rule.points }}</span>
      </li>
    </ul>
    <p class="guide__note">
      글을 지우거나 공감이 취소되면 받은 점수도 돌아가요. 랭크는 내려가지 않아요.
    </p>
  </section>
</template>

<style scoped>
.guide {
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
  padding: var(--sp-6);
}

.guide__title {
  font-family: var(--font-serif);
  font-size: var(--fs-18);
  font-weight: 700;
  color: var(--text-strong);
}

.guide__subtitle {
  margin-top: var(--sp-2);
  font-size: var(--fs-14);
  font-weight: 700;
  color: var(--text-strong);
}

.guide__ranks,
.guide__rules {
  display: flex;
  flex-direction: column;
  gap: var(--sp-1);
}

.guide__rank,
.guide__rule {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  min-height: 36px;
  padding: 0 var(--sp-3);
  font-size: var(--fs-14);
  border-radius: var(--radius-sm);
}

.guide__rank {
  background: var(--warm-50);
}

.guide__rank-icon {
  font-size: var(--fs-18);
}

.guide__rank-label {
  font-weight: 700;
  color: var(--rank-color);
}

.guide__rank-points,
.guide__rule-points {
  margin-left: auto;
  font-weight: 600;
  color: var(--text-muted);
  font-variant-numeric: tabular-nums;
}

.guide__rule-label {
  color: var(--text);
}

.guide__rule-points {
  color: var(--garden-600);
}

.guide__note {
  font-size: var(--fs-12);
  line-height: 1.6;
  color: var(--text-muted);
}
</style>
