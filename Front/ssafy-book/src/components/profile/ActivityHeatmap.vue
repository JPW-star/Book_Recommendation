<script setup>
/**
 * ActivityHeatmap — 한 해의 활동 달력(주 × 요일 격자, 5단계 초록 농도).
 * 격자는 시각 전용(aria-hidden, 칸마다 title 툴팁)이고, 스크린리더에는 요약 문장과 월별 합계를 읽어 준다.
 *
 * Props: year(필수), activity({"YYYY-MM-DD": n}), today('YYYY-MM-DD', 이후 날짜는 흐리게)
 */
import { computed } from 'vue'

import { formatDate, formatNumber } from '@/utils/format'
import { HEATMAP_THRESHOLDS, WEEKDAY_LABELS, buildHeatmap } from './heatmap'

const props = defineProps({
  year: { type: Number, required: true },
  activity: { type: Object, default: () => ({}) },
  today: { type: String, default: null },
})

const heatmap = computed(() => buildHeatmap(props.year, props.activity, { today: props.today }))

const summary = computed(() => {
  const { total, activeDays, busiest } = heatmap.value
  if (!total) return `${props.year}년에는 아직 활동 기록이 없어요.`
  const best = busiest
    ? ` 가장 활발했던 날은 ${formatDate(busiest.date, { style: 'short' })}(${busiest.count}회)이에요.`
    : ''
  return `${props.year}년에 ${formatNumber(activeDays)}일, 총 ${formatNumber(total)}번 활동했어요.${best}`
})

const monthlyText = computed(
  () => '월별 활동: ' + heatmap.value.monthTotals.map((n, i) => `${i + 1}월 ${n}회`).join(', '),
)

const legend = [0, 1, 2, 3, 4].map((level) => ({
  level,
  text: level === 0 ? '활동 없음' : `${HEATMAP_THRESHOLDS[level - 1]}회 이상`,
}))

const cellTitle = (day) => `${formatDate(day.date, { style: 'short' })} · ${day.count}회`
</script>

<template>
  <figure class="heatmap">
    <figcaption class="heatmap__caption">
      <h3 class="heatmap__title">활동 달력</h3>
      <p class="heatmap__summary">{{ summary }}</p>
      <p class="sr-only">{{ monthlyText }}</p>
    </figcaption>

    <div class="heatmap__scroll" role="region" aria-label="활동 달력, 가로로 스크롤" tabindex="0">
      <div class="heatmap__chart" aria-hidden="true" :style="{ '--weeks': heatmap.weeks.length }">
        <div class="heatmap__months">
          <span
            v-for="m in heatmap.monthLabels"
            :key="m.month"
            :style="{ gridColumn: `${m.week + 1}` }"
          >
            {{ m.label }}
          </span>
        </div>
        <div class="heatmap__weekdays">
          <span v-for="(label, i) in WEEKDAY_LABELS" :key="label">{{ i % 2 ? label : '' }}</span>
        </div>
        <div class="heatmap__grid">
          <template v-for="(week, w) in heatmap.weeks" :key="w">
            <span
              v-for="(day, d) in week"
              :key="`${w}-${d}`"
              class="heatmap__cell"
              :class="day ? [`is-l${day.level}`, { 'is-future': day.future }] : 'is-blank'"
              :title="day ? cellTitle(day) : undefined"
            />
          </template>
        </div>
      </div>
    </div>

    <div class="heatmap__legend" aria-hidden="true">
      <span>적음</span>
      <span
        v-for="item in legend"
        :key="item.level"
        class="heatmap__cell"
        :class="`is-l${item.level}`"
        :title="item.text"
      />
      <span>많음</span>
    </div>
  </figure>
</template>

<style scoped>
.heatmap {
  --cell: 12px;
  --gap: 3px;

  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  margin: 0;
}

.heatmap__title {
  margin: 0;
  font-family: var(--font-serif);
  font-size: var(--fs-18);
  color: var(--text-strong);
}

.heatmap__summary {
  margin: var(--sp-1) 0 0;
  font-size: var(--fs-14);
  color: var(--text);
}

.heatmap__scroll {
  overflow-x: auto;
  padding-bottom: var(--sp-2);
  border-radius: var(--radius-sm);
}

.heatmap__chart {
  display: grid;
  grid-template-columns: 20px auto;
  grid-template-rows: auto auto;
  column-gap: var(--sp-2);
  row-gap: var(--sp-1);
  width: max-content;
}

.heatmap__months {
  grid-column: 2;
  display: grid;
  grid-template-columns: repeat(var(--weeks), var(--cell));
  column-gap: var(--gap);
  font-size: var(--fs-12);
  color: var(--text-muted);
  white-space: nowrap;
}

.heatmap__weekdays {
  grid-row: 2;
  display: grid;
  grid-template-rows: repeat(7, var(--cell));
  row-gap: var(--gap);
  font-size: 10px;
  line-height: var(--cell);
  color: var(--text-muted);
}

.heatmap__grid {
  grid-row: 2;
  grid-column: 2;
  display: grid;
  grid-template-rows: repeat(7, var(--cell));
  grid-auto-flow: column;
  grid-auto-columns: var(--cell);
  gap: var(--gap);
}

.heatmap__cell {
  display: inline-block;
  width: var(--cell);
  height: var(--cell);
  border-radius: 3px;
}

.is-blank {
  visibility: hidden;
}

.is-l0 {
  background: var(--warm-200);
}

.is-l1 {
  background: var(--garden-200);
}

.is-l2 {
  background: var(--garden-300);
}

.is-l3 {
  background: var(--garden-500);
}

.is-l4 {
  background: var(--garden-700);
}

.is-future {
  background: transparent;
  box-shadow: inset 0 0 0 1px var(--warm-200);
}

.heatmap__legend {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: var(--gap);
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.heatmap__legend > span:first-child {
  margin-right: var(--sp-1);
}

.heatmap__legend > span:last-child {
  margin-left: var(--sp-1);
}

@media (min-width: 1024px) {
  .heatmap {
    --cell: 14px;
  }
}
</style>
