<script setup>
/**
 * RankingPodium — 1~3위 시상대. DOM 순서는 1·2·3위(스크린리더), 768px 이상에서는 화면상 2·1·3 으로 배치한다.
 *
 * Props
 * - entries (필수): [{ position, user: {id, username, rank, reputation} }] (최대 3개)
 * - meUsername: 내 항목 강조
 */
import { getRank } from '@/utils/constants'
import { formatNumber } from '@/utils/format'
import UserAvatar from '@/components/common/UserAvatar.vue'

defineProps({
  entries: { type: Array, required: true },
  meUsername: { type: String, default: '' },
})

const MEDALS = { 1: '🥇', 2: '🥈', 3: '🥉' }
</script>

<template>
  <ol class="podium list-reset" aria-label="상위 3명">
    <li
      v-for="{ position, user } in entries"
      :key="user.id ?? user.username"
      class="podium__item"
      :class="[`podium__item--${position}`, { 'is-me': user.username === meUsername }]"
    >
      <span class="podium__medal" aria-hidden="true">{{ MEDALS[position] }}</span>
      <span class="sr-only">{{ position }}위</span>
      <UserAvatar
        :username="user.username"
        :rank="user.rank"
        :size="position === 1 ? 'xl' : 'lg'"
        show-rank
      />
      <RouterLink
        :to="{ name: 'profile', params: { username: user.username } }"
        class="podium__name"
      >
        {{ user.username }}
        <span v-if="user.username === meUsername" class="podium__me">나</span>
      </RouterLink>
      <span class="podium__rank" :style="{ '--rank-color': getRank(user.rank).color }">
        {{ getRank(user.rank).icon }} {{ getRank(user.rank).label }}
      </span>
      <span class="podium__points">{{ formatNumber(user.reputation) }}점</span>
      <span class="podium__stand" aria-hidden="true">{{ position }}</span>
    </li>
  </ol>
</template>

<style scoped>
.podium {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  align-items: end;
  gap: var(--sp-4);
}

.podium__item {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-2);
  padding: var(--sp-6) var(--sp-4) 0;
  text-align: center;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-xl) var(--radius-xl) var(--radius-md) var(--radius-md);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.podium__item--1 {
  order: 2;
  padding-top: var(--sp-8);
  background: linear-gradient(180deg, var(--gold-soft) 0%, var(--surface) 60%);
  border-color: var(--gold);
}

.podium__item--2 {
  order: 1;
}

.podium__item--3 {
  order: 3;
}

.podium__item.is-me {
  box-shadow:
    0 0 0 3px var(--garden-300),
    var(--shadow-sm);
}

.podium__medal {
  position: absolute;
  top: var(--sp-2);
  left: var(--sp-3);
  font-size: var(--fs-24);
}

.podium__name {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  max-width: 100%;
  margin-top: var(--sp-1);
  font-size: var(--fs-18);
  font-weight: 700;
  color: var(--text-strong);
  text-decoration: none;
  overflow-wrap: anywhere;
}

.podium__name:hover {
  color: var(--garden-600);
  text-decoration: underline;
}

.podium__me {
  padding: 0 var(--sp-2);
  font-size: var(--fs-12);
  color: var(--text-inverse);
  background: var(--garden-600);
  border-radius: var(--radius-pill);
}

.podium__rank {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--rank-color);
}

.podium__points {
  font-family: var(--font-serif);
  font-size: var(--fs-20);
  font-weight: 700;
  color: var(--garden-700);
}

.podium__stand {
  display: grid;
  place-items: center;
  width: calc(100% + var(--sp-8));
  height: 48px;
  margin-top: var(--sp-2);
  font-family: var(--font-serif);
  font-size: var(--fs-24);
  font-weight: 700;
  color: var(--garden-700);
  background: var(--garden-100);
}

.podium__item--1 .podium__stand {
  height: 72px;
  color: var(--warning-text);
  background: var(--gold-soft);
}

.podium__item--3 .podium__stand {
  height: 36px;
  background: var(--warm-200);
}

@media (max-width: 768px) {
  .podium {
    grid-template-columns: 1fr;
    gap: var(--sp-3);
  }

  .podium__item {
    flex-direction: row;
    flex-wrap: wrap;
    order: 0;
    padding: var(--sp-4) var(--sp-4) var(--sp-4) var(--sp-12);
    text-align: left;
    border-radius: var(--radius-lg);
  }

  .podium__item--1 {
    order: 0;
    padding-top: var(--sp-4);
  }

  .podium__medal {
    top: 50%;
    transform: translateY(-50%);
  }

  .podium__stand {
    display: none;
  }

  .podium__item :deep(.avatar) {
    --avatar-size: 48px;
  }

  .podium__points {
    margin-left: auto;
    font-size: var(--fs-18);
  }
}
</style>
