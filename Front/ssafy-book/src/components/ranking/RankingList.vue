<script setup>
/**
 * RankingList — 순위 목록(4위부터, 또는 2페이지 이후 전체). 내 항목은 강조한다.
 *
 * Props
 * - entries (필수): [{ position, user: {id, username, rank, reputation} }]
 * - meUsername: 내 항목 강조
 */
import { getRank } from '@/utils/constants'
import { formatNumber } from '@/utils/format'
import UserAvatar from '@/components/common/UserAvatar.vue'

defineProps({
  entries: { type: Array, required: true },
  meUsername: { type: String, default: '' },
})
</script>

<template>
  <ol class="ranking-list list-reset">
    <li
      v-for="{ position, user } in entries"
      :key="user.id ?? user.username"
      class="ranking-list__row"
      :class="{ 'is-me': user.username === meUsername }"
    >
      <span class="ranking-list__position">
        <span class="sr-only">{{ position }}위</span>
        <span aria-hidden="true">{{ position }}</span>
      </span>
      <UserAvatar :username="user.username" :rank="user.rank" size="sm" show-rank />
      <span class="ranking-list__who">
        <RouterLink
          :to="{ name: 'profile', params: { username: user.username } }"
          class="ranking-list__name"
        >
          {{ user.username }}
        </RouterLink>
        <span v-if="user.username === meUsername" class="ranking-list__me">나</span>
        <span class="ranking-list__rank" :style="{ '--rank-color': getRank(user.rank).color }">
          {{ getRank(user.rank).icon }} {{ getRank(user.rank).label }}
        </span>
      </span>
      <span class="ranking-list__points">
        {{ formatNumber(user.reputation) }}<span class="ranking-list__unit">점</span>
      </span>
    </li>
  </ol>
</template>

<style scoped>
.ranking-list {
  display: flex;
  flex-direction: column;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
  overflow: hidden;
}

.ranking-list__row {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  min-height: 64px;
  padding: var(--sp-3) var(--sp-5);
  border-bottom: 1px solid var(--warm-200);
}

.ranking-list__row:last-child {
  border-bottom: 0;
}

.ranking-list__row.is-me {
  background: var(--garden-50);
  box-shadow: inset 4px 0 0 var(--garden-500);
}

.ranking-list__position {
  flex-shrink: 0;
  width: 40px;
  font-family: var(--font-serif);
  font-size: var(--fs-18);
  font-weight: 700;
  color: var(--garden-600);
  text-align: center;
}

.ranking-list__who {
  display: flex;
  flex: 1;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-1) var(--sp-2);
  min-width: 0;
}

.ranking-list__name {
  font-weight: 700;
  color: var(--text-strong);
  text-decoration: none;
  overflow-wrap: anywhere;
}

.ranking-list__name:hover {
  color: var(--garden-600);
  text-decoration: underline;
}

.ranking-list__me {
  padding: 0 var(--sp-2);
  font-size: var(--fs-12);
  color: var(--text-inverse);
  background: var(--garden-600);
  border-radius: var(--radius-pill);
}

.ranking-list__rank {
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--rank-color);
}

.ranking-list__points {
  flex-shrink: 0;
  font-weight: 700;
  color: var(--garden-700);
  font-variant-numeric: tabular-nums;
}

.ranking-list__unit {
  margin-left: 2px;
  font-size: var(--fs-12);
  font-weight: 500;
  color: var(--text-muted);
}

@media (max-width: 480px) {
  .ranking-list__row {
    gap: var(--sp-2);
    padding: var(--sp-3);
  }

  .ranking-list__position {
    width: 28px;
    font-size: var(--fs-16);
  }
}
</style>
