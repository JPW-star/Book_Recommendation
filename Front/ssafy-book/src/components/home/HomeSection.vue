<script setup>
/**
 * HomeSection — 홈 섹션 틀: <section aria-labelledby> + 작은 머리말 + h2 + 설명 + '더 보기' 링크.
 *
 * Props
 * - title (필수), description, eyebrow
 * - moreTo: '더 보기' 링크(RouteLocationRaw) / moreLabel: 링크 문구(기본 '더 보기')
 *
 * Slots: default(본문), actions(제목 오른쪽 추가 버튼)
 */
import { useId } from 'vue'
import { RouterLink } from 'vue-router'

import AppIcon from '@/components/common/AppIcon.vue'

defineProps({
  title: { type: String, required: true },
  description: { type: String, default: '' },
  eyebrow: { type: String, default: '' },
  moreTo: { type: [String, Object], default: null },
  moreLabel: { type: String, default: '더 보기' },
})

const headingId = `home-section-${useId()}`
</script>

<template>
  <section class="home-section" :aria-labelledby="headingId">
    <div class="home-section__head">
      <div class="home-section__text">
        <p v-if="eyebrow" class="home-section__eyebrow">{{ eyebrow }}</p>
        <h2 :id="headingId" class="home-section__title">{{ title }}</h2>
        <p v-if="description" class="home-section__description">{{ description }}</p>
      </div>
      <div v-if="moreTo || $slots.actions" class="home-section__actions">
        <slot name="actions" />
        <RouterLink v-if="moreTo" :to="moreTo" class="home-section__more">
          {{ moreLabel }}<span class="sr-only">: {{ title }}</span>
          <AppIcon name="arrow-right" :size="16" />
        </RouterLink>
      </div>
    </div>
    <slot />
  </section>
</template>

<style scoped>
.home-section {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.home-section__head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--sp-3) var(--sp-6);
}

.home-section__text {
  display: flex;
  flex-direction: column;
  gap: var(--sp-1);
  min-width: 0;
}

.home-section__eyebrow {
  font-size: var(--fs-12);
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--garden-600);
}

.home-section__title {
  font-family: var(--font-serif);
  font-size: var(--fs-32);
  line-height: 1.3;
  color: var(--text-strong);
}

.home-section__description {
  color: var(--text-muted);
}

.home-section__actions {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
}

.home-section__more {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-700);
  text-decoration: none;
  border-radius: var(--radius-sm);
}

.home-section__more:hover {
  color: var(--garden-900);
  text-decoration: underline;
  text-underline-offset: 3px;
}

@media (max-width: 768px) {
  .home-section__title {
    font-size: var(--fs-24);
  }
}
</style>
