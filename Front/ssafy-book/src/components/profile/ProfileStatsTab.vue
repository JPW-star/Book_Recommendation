<script setup>
/**
 * 통계 탭 — GET /users/{username}/stats/?year= . 연도 전환(가입한 해 ~ 올해), 활동 달력, 월별 완독,
 * 장르 분포, 서재 현황. 연도를 바꾸는 동안에는 이전 결과를 흐리게 두고 새 결과로 바꾼다.
 * Props: username(필수), joinedYear(가입 연도 — 이전 해 버튼의 하한)
 */
import { computed, ref, watch } from 'vue'

import { getUserStats } from '@/api/users'
import { useAsync } from '@/composables/useAsync'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import ActivityHeatmap from './ActivityHeatmap.vue'
import GenreBars from './GenreBars.vue'
import MonthlyReadChart from './MonthlyReadChart.vue'
import ShelfCountTiles from './ShelfCountTiles.vue'
import { currentYear, todayKey } from './heatmap'

const props = defineProps({
  username: { type: String, required: true },
  joinedYear: { type: Number, default: null },
})

const thisYear = currentYear()
const today = todayKey()
const year = ref(thisYear)
const minYear = computed(() => Math.min(thisYear, props.joinedYear || thisYear))

const {
  data: stats,
  error,
  loading,
  execute,
} = useAsync((y) => getUserStats(props.username, { year: y }))

watch(year, (y) => execute(y), { immediate: true })
</script>

<template>
  <div class="stats-tab">
    <div class="stats-tab__year" role="group" aria-label="통계 연도">
      <BaseButton
        variant="ghost"
        size="sm"
        icon-only
        aria-label="이전 해"
        :disabled="year <= minYear"
        @click="year -= 1"
      >
        <AppIcon name="chevron-left" />
      </BaseButton>
      <p class="stats-tab__year-label" aria-live="polite">{{ year }}년</p>
      <BaseButton
        variant="ghost"
        size="sm"
        icon-only
        aria-label="다음 해"
        :disabled="year >= thisYear"
        @click="year += 1"
      >
        <AppIcon name="chevron-right" />
      </BaseButton>
    </div>

    <EmptyState
      v-if="error"
      tone="error"
      icon="🥀"
      :heading-level="3"
      title="통계를 불러오지 못했어요"
      :description="error.message"
    >
      <template #action>
        <BaseButton variant="secondary" @click="execute(year)">다시 시도</BaseButton>
      </template>
    </EmptyState>

    <div v-else-if="!stats" class="stats-tab__loading" aria-busy="true">
      <span class="sr-only" role="status">통계를 불러오는 중</span>
      <Skeleton height="200px" radius="lg" />
      <div class="stats-tab__row">
        <Skeleton height="260px" radius="lg" />
        <Skeleton height="260px" radius="lg" />
      </div>
    </div>

    <div v-else class="stats-tab__content" :class="{ 'is-stale': loading }" :aria-busy="loading">
      <div class="stats-card">
        <ActivityHeatmap :year="year" :activity="stats.activity ?? {}" :today="today" />
      </div>
      <div class="stats-tab__row">
        <div class="stats-card">
          <MonthlyReadChart :year="year" :read-by-month="stats.read_by_month ?? {}" />
        </div>
        <div class="stats-card">
          <GenreBars :items="stats.genre_distribution ?? []" />
        </div>
      </div>
      <div class="stats-card">
        <ShelfCountTiles :counts="stats.shelf_counts ?? {}" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.stats-tab {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.stats-tab__year {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--sp-3);
}

.stats-tab__year-label {
  min-width: 5em;
  margin: 0;
  font-family: var(--font-serif);
  font-size: var(--fs-20);
  font-weight: 700;
  text-align: center;
  color: var(--text-strong);
}

.stats-tab__loading,
.stats-tab__content {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.stats-tab__content {
  transition: opacity var(--dur-fast) var(--ease);
}

.stats-tab__content.is-stale {
  opacity: 0.6;
}

.stats-tab__row {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--sp-6);
}

.stats-card {
  min-width: 0;
  padding: var(--sp-6);
  background: var(--surface);
  border: 1px solid var(--warm-200);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
}

@media (max-width: 1024px) {
  .stats-tab__row {
    grid-template-columns: minmax(0, 1fr);
  }
}

@media (max-width: 480px) {
  .stats-card {
    padding: var(--sp-4);
  }
}
</style>
