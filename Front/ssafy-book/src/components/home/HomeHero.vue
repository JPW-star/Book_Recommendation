<script setup>
/**
 * HomeHero — 홈 첫 화면. 페이지의 유일한 h1, 소개 문구, CTA(도서 둘러보기 / AI 추천), 추천 도서 표지 더미.
 * 배경의 원·잎사귀는 모두 장식(aria-hidden)이며 움직이지 않는다.
 */
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import HeroBookStack from './HeroBookStack.vue'

const LEAF = 'M30 6C30 6 44 16 44 30C44 44 30 54 30 54C30 54 16 44 16 30C16 16 30 6 30 6Z'
</script>

<template>
  <section class="hero" aria-labelledby="home-hero-title">
    <div class="hero__decor" aria-hidden="true">
      <span class="hero__circle hero__circle--1" />
      <span class="hero__circle hero__circle--2" />
      <span class="hero__glow" />
      <svg class="hero__leaf hero__leaf--1" viewBox="0 0 60 60"><path :d="LEAF" /></svg>
      <svg class="hero__leaf hero__leaf--2" viewBox="0 0 60 60"><path :d="LEAF" /></svg>
      <svg class="hero__leaf hero__leaf--3" viewBox="0 0 60 60"><path :d="LEAF" /></svg>
    </div>

    <div class="hero__inner container">
      <div class="hero__copy">
        <p class="hero__eyebrow">
          <AppIcon name="leaf" :size="16" />
          Book the Garden
        </p>
        <h1 id="home-hero-title" class="hero__title">
          읽을수록 성장하는<br />
          <span class="hero__highlight">독서 정원</span>
        </h1>
        <p class="hero__lead">
          한 권의 책, 하나의 기록이 성장이 됩니다.<br />
          서재를 가꾸고 생각을 나누며 나만의 정원을 키워 보세요.
        </p>
        <div class="hero__actions">
          <BaseButton size="lg" :to="{ name: 'books' }">
            도서 둘러보기
            <template #icon-right><AppIcon name="arrow-right" :size="18" /></template>
          </BaseButton>
          <BaseButton size="lg" variant="secondary" :to="{ name: 'ai' }">
            <template #icon><AppIcon name="sparkles" :size="18" /></template>
            AI 추천 받기
          </BaseButton>
        </div>
      </div>

      <HeroBookStack class="hero__visual" />
    </div>
  </section>
</template>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, var(--warm-50) 0%, var(--warm-200) 100%);
  border-bottom: 1px solid var(--border);
}

.hero__decor {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.hero__circle {
  position: absolute;
  border-radius: 50%;
  background: var(--garden-100);
  opacity: 0.6;
}

.hero__circle--1 {
  width: 320px;
  height: 320px;
  top: 8%;
  right: -6%;
}

.hero__circle--2 {
  width: 200px;
  height: 200px;
  bottom: -12%;
  left: -6%;
}

.hero__glow {
  position: absolute;
  top: 50%;
  right: 18%;
  width: 520px;
  height: 520px;
  transform: translateY(-50%);
  background: radial-gradient(circle, var(--surface) 0%, transparent 65%);
  opacity: 0.8;
}

.hero__leaf {
  position: absolute;
  fill: var(--garden-500);
  opacity: 0.1;
}

.hero__leaf--1 {
  width: 64px;
  top: 18%;
  left: 12%;
  transform: rotate(-24deg);
}

.hero__leaf--2 {
  width: 44px;
  top: 64%;
  right: 22%;
  transform: rotate(32deg);
  opacity: 0.08;
}

.hero__leaf--3 {
  width: 52px;
  bottom: 12%;
  left: 46%;
  transform: rotate(12deg);
  opacity: 0.07;
}

.hero__inner {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
  align-items: center;
  gap: var(--sp-12);
  padding-block: var(--sp-16);
  min-height: min(640px, calc(100vh - var(--header-h)));
}

.hero__copy {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--sp-5);
}

.hero__eyebrow {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-2);
  padding: var(--sp-1) var(--sp-3);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-700);
  background: var(--header-bg);
  border: 1px solid var(--garden-100);
  border-radius: var(--radius-pill);
}

.hero__title {
  font-family: var(--font-serif);
  font-size: clamp(var(--fs-32), 5vw, 3.5rem);
  font-weight: 700;
  line-height: 1.3;
  color: var(--text-strong);
  word-break: keep-all;
}

.hero__highlight {
  color: var(--garden-600);
  text-decoration: underline;
  text-decoration-color: var(--garden-200);
  text-decoration-thickness: 0.18em;
  text-underline-offset: 0.12em;
}

.hero__lead {
  max-width: 520px;
  font-size: var(--fs-18);
  line-height: 1.7;
  color: var(--text);
  word-break: keep-all;
}

.hero__actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-3);
  margin-top: var(--sp-2);
}

@media (max-width: 1024px) {
  .hero__inner {
    grid-template-columns: minmax(0, 1fr);
    gap: var(--sp-8);
    min-height: 0;
    padding-block: var(--sp-12);
  }

  .hero__copy {
    align-items: center;
    text-align: center;
  }

  .hero__actions {
    justify-content: center;
  }
}

@media (max-width: 480px) {
  .hero__inner {
    padding-block: var(--sp-10);
  }

  .hero__lead {
    font-size: var(--fs-16);
  }

  .hero__lead br {
    display: none;
  }

  .hero__actions {
    flex-direction: column;
    align-items: stretch;
    width: 100%;
  }
}
</style>
