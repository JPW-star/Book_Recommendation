<script setup>
/**
 * 홈 — 히어로(h1, 추천 3권) → 당신을 위한 추천(로그인 시) → 이번 주 인기 도서 → 카테고리 → 지금 뜨는 이야기 → 서비스 소개.
 * 섹션마다 따로 불러오고 따로 실패한다(한 섹션의 오류가 다른 섹션을 막지 않는다).
 */
import { storeToRefs } from 'pinia'

import { useAuthStore } from '@/stores/auth'
import PageShell from '@/components/layout/PageShell.vue'
import CategorySection from '@/components/home/CategorySection.vue'
import FeatureIntro from '@/components/home/FeatureIntro.vue'
import ForYouSection from '@/components/home/ForYouSection.vue'
import HomeHero from '@/components/home/HomeHero.vue'
import TopBooksSection from '@/components/home/TopBooksSection.vue'
import TrendingThreadsSection from '@/components/home/TrendingThreadsSection.vue'

const { isLoggedIn } = storeToRefs(useAuthStore())
</script>

<template>
  <div class="home">
    <HomeHero />
    <PageShell>
      <div class="home__sections">
        <ForYouSection v-if="isLoggedIn" />
        <TopBooksSection />
        <CategorySection />
        <TrendingThreadsSection />
        <FeatureIntro />
      </div>
    </PageShell>
  </div>
</template>

<style scoped>
.home__sections {
  display: flex;
  flex-direction: column;
  gap: var(--sp-16);
  padding-top: var(--sp-6);
}

@media (max-width: 768px) {
  .home__sections {
    gap: var(--sp-12);
    padding-top: 0;
  }
}
</style>
