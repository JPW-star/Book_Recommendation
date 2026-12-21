<script setup>
/**
 * FeatureIntro — 서비스 소개 카드. 카드 내용은 FEATURES 배열 하나로 관리한다(복붙 블록 없음).
 * 카드 전체가 링크 영역이지만 실제 링크는 하나(stretched link)라 Tab 한 번에 카드 하나다.
 */
import { RouterLink } from 'vue-router'

import AppIcon from '@/components/common/AppIcon.vue'
import HomeSection from './HomeSection.vue'

const FEATURES = [
  {
    icon: 'sparkles',
    title: 'AI 맞춤 큐레이션',
    text: '기분과 난이도, 읽고 싶은 이야기를 알려 주면 AI가 세 권을 골라 이유와 함께 추천해요.',
    to: { name: 'ai' },
    cta: 'AI 추천 받기',
  },
  {
    icon: 'bookmark',
    title: '나만의 서재',
    text: '읽고 싶은 책, 읽는 중인 책, 다 읽은 책을 담고 별점과 날짜로 독서 기록을 남겨요.',
    to: { name: 'books' },
    cta: '책 담으러 가기',
  },
  {
    icon: 'users',
    title: '함께 읽는 커뮤니티',
    text: '책마다 남긴 생각을 나누고, 좋아요와 댓글로 다른 독자와 이야기해요.',
    to: { name: 'threads' },
    cta: '이야기 둘러보기',
  },
  {
    icon: 'trophy',
    title: '자라나는 정원',
    text: '기록하고 출석할수록 씨앗이 꽃으로 자라요. 배지를 모으고 랭킹에 올라 보세요.',
    to: { name: 'ranking' },
    cta: '랭킹 보기',
  },
]
</script>

<template>
  <HomeSection
    eyebrow="About"
    title="정원에서 할 수 있는 일"
    description="읽고, 담고, 나누고, 자라는 독서 생활을 한곳에서."
  >
    <ul class="features">
      <li v-for="feature in FEATURES" :key="feature.title" class="feature">
        <span class="feature__icon" aria-hidden="true">
          <AppIcon :name="feature.icon" :size="22" />
        </span>
        <h3 class="feature__title">{{ feature.title }}</h3>
        <p class="feature__text">{{ feature.text }}</p>
        <RouterLink :to="feature.to" class="feature__link">
          {{ feature.cta }}
          <AppIcon name="arrow-right" :size="16" />
        </RouterLink>
      </li>
    </ul>
  </HomeSection>
</template>

<style scoped>
.features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: var(--sp-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.feature {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
  padding: var(--sp-6);
  background: linear-gradient(160deg, var(--surface) 0%, var(--warm-100) 100%);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  transition:
    border-color var(--dur-fast) var(--ease),
    box-shadow var(--dur) var(--ease),
    transform var(--dur) var(--ease);
}

.feature:hover {
  border-color: var(--garden-200);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.feature:has(.feature__link:focus-visible) {
  box-shadow: var(--focus-ring);
}

.feature__icon {
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  color: var(--garden-700);
  background: var(--garden-100);
  border-radius: var(--radius-md);
}

.feature__title {
  font-size: var(--fs-18);
  color: var(--text-strong);
}

.feature__text {
  flex: 1;
  font-size: var(--fs-14);
  line-height: 1.7;
  color: var(--text);
  word-break: keep-all;
}

.feature__link {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-700);
  text-decoration: none;
}

.feature__link:focus-visible {
  box-shadow: none;
}

.feature__link::after {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
}

.feature:hover .feature__link {
  color: var(--garden-900);
  text-decoration: underline;
  text-underline-offset: 3px;
}
</style>
