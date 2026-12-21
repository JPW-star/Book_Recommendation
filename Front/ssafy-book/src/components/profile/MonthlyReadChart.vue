<script setup>
/**
 * MonthlyReadChart — 월별 완독 권수 막대(1~12월). 막대는 시각 전용이고 같은 값을 숨긴 표로도 제공한다.
 * Props: year(필수), readByMonth({"1".."12": n})
 */
import { computed } from 'vue'

import { formatNumber } from '@/utils/format'

const props = defineProps({
  year: { type: Number, required: true },
  readByMonth: { type: Object, default: () => ({}) },
})

const months = computed(() =>
  Array.from({ length: 12 }, (_, i) => {
    const n = Number(props.readByMonth?.[String(i + 1)])
    return { month: i + 1, count: Number.isFinite(n) && n > 0 ? Math.floor(n) : 0 }
  }),
)
const max = computed(() => Math.max(0, ...months.value.map((m) => m.count)))
const total = computed(() => months.value.reduce((sum, m) => sum + m.count, 0))
const captionText = computed(() => `${props.year}년 월별 완독 권수`)
const height = (count) => (max.value ? `${(count / max.value) * 100}%` : '0%')
</script>

<template>
  <figure class="month-chart">
    <figcaption>
      <h3 class="month-chart__title">월별 완독</h3>
      <p class="month-chart__summary">
        {{ year }}년에 <strong>{{ formatNumber(total) }}권</strong>을 다 읽었어요
      </p>
    </figcaption>

    <div class="month-chart__plot" :class="{ 'is-empty': !total }" aria-hidden="true">
      <div
        v-for="m in months"
        :key="m.month"
        class="month-chart__col"
        :title="`${m.month}월 ${m.count}권`"
      >
        <div class="month-chart__track">
          <span v-if="m.count" class="month-chart__value">{{ m.count }}</span>
          <span class="month-chart__bar" :style="{ height: height(m.count) }" />
        </div>
        <span class="month-chart__label">{{ m.month }}</span>
      </div>
    </div>
    <p v-if="!total" class="month-chart__empty">이 해에는 다 읽은 책이 없어요.</p>

    <table class="sr-only">
      <caption>
        {{
          captionText
        }}
      </caption>
      <thead>
        <tr>
          <th scope="col">월</th>
          <th scope="col">완독 권수</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="m in months" :key="m.month">
          <th scope="row">{{ m.month }}월</th>
          <td>{{ m.count }}권</td>
        </tr>
      </tbody>
    </table>
  </figure>
</template>

<style scoped>
.month-chart {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  margin: 0;
}

.month-chart__title {
  margin: 0;
  font-family: var(--font-serif);
  font-size: var(--fs-18);
  color: var(--text-strong);
}

.month-chart__summary {
  margin: var(--sp-1) 0 0;
  font-size: var(--fs-14);
  color: var(--text);
}

.month-chart__summary strong {
  color: var(--text-strong);
}

.month-chart__plot {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 2px;
  border-bottom: 1px solid var(--warm-300);
}

.month-chart__plot.is-empty {
  opacity: 0.5;
}

.month-chart__col {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.month-chart__track {
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  align-items: center;
  width: 100%;
  height: 160px;
  padding-top: 20px; /* 값 라벨 자리 — 막대 % 높이는 나머지 영역 기준 */
  box-sizing: border-box;
}

.month-chart__value {
  margin-bottom: 2px;
  font-size: var(--fs-12);
  font-weight: 600;
  color: var(--text);
}

.month-chart__bar {
  width: min(70%, 24px);
  min-height: 0;
  background: var(--garden-500);
  border-radius: 4px 4px 0 0;
  transition: height var(--dur) var(--ease);
}

.month-chart__label {
  padding: var(--sp-1) 0;
  font-size: var(--fs-12);
  color: var(--text-muted);
}

.month-chart__empty {
  margin: 0;
  font-size: var(--fs-14);
  color: var(--text-muted);
  text-align: center;
}

@media (prefers-reduced-motion: reduce) {
  .month-chart__bar {
    transition: none;
  }
}
</style>
