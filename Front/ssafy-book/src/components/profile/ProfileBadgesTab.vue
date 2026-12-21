<script setup>
/**
 * 배지 탭 — UserPublic.badges(BadgeOut[]). acquired_at 이 있으면 획득, null 이면 잠김.
 * 획득한 배지를 최근 순으로 먼저, 그다음 잠긴 배지를 보여 준다.
 * Props: badges(BadgeOut[]), isMe
 */
import { computed } from 'vue'

import { formatDate } from '@/utils/format'
import EmptyState from '@/components/common/EmptyState.vue'
import BadgeIcon from './BadgeIcon.vue'
import { resolveBadge } from './badges'

const props = defineProps({
  badges: { type: Array, default: () => [] },
  isMe: { type: Boolean, default: false },
})

const items = computed(() =>
  props.badges
    .map((badge) => ({ ...resolveBadge(badge), locked: !badge.acquired_at }))
    .sort((a, b) => {
      if (a.locked !== b.locked) return a.locked ? 1 : -1
      return String(b.acquiredAt ?? '').localeCompare(String(a.acquiredAt ?? ''))
    }),
)
const acquiredCount = computed(() => items.value.filter((b) => !b.locked).length)
</script>

<template>
  <EmptyState
    v-if="!items.length"
    icon="🏅"
    :heading-level="3"
    title="아직 배지가 없어요"
    :description="isMe ? '기록을 남기고 출석하면 배지가 피어나요.' : ''"
  />
  <div v-else class="badges-tab">
    <p class="badges-tab__summary">
      배지 <strong>{{ items.length }}개</strong> 중 <strong>{{ acquiredCount }}개</strong>를
      모았어요
    </p>
    <ul class="badges-tab__grid list-reset">
      <li
        v-for="badge in items"
        :key="badge.code"
        class="badges-tab__item"
        :class="{ 'is-locked': badge.locked }"
      >
        <BadgeIcon :badge="badge" :locked="badge.locked" size="lg" />
        <h3 class="badges-tab__name">{{ badge.name }}</h3>
        <p v-if="badge.description" class="badges-tab__desc">{{ badge.description }}</p>
        <p class="badges-tab__date">
          <template v-if="badge.locked">아직 획득하지 못했어요</template>
          <template v-else>{{ formatDate(badge.acquiredAt) }} 획득</template>
        </p>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.badges-tab {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.badges-tab__summary {
  margin: 0;
  color: var(--text);
}

.badges-tab__summary strong {
  color: var(--text-strong);
}

.badges-tab__grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: var(--sp-4);
  margin: 0;
}

.badges-tab__item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-2);
  padding: var(--sp-6) var(--sp-4);
  text-align: center;
  background: var(--surface);
  border: 1px solid var(--warm-200);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
}

.badges-tab__item.is-locked {
  background: var(--surface-muted);
  box-shadow: none;
}

.badges-tab__name {
  margin: var(--sp-2) 0 0;
  font-family: var(--font-serif);
  font-size: var(--fs-18);
  color: var(--text-strong);
}

.badges-tab__desc {
  margin: 0;
  font-size: var(--fs-14);
  color: var(--text);
}

.badges-tab__date {
  margin: auto 0 0;
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--text-muted);
}

.badges-tab__item:not(.is-locked) .badges-tab__date {
  color: var(--warning-text);
}

@media (max-width: 480px) {
  .badges-tab__grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: var(--sp-3);
  }

  .badges-tab__item {
    padding: var(--sp-4) var(--sp-2);
  }
}
</style>
