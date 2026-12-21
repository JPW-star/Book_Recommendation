<script setup>
/**
 * 홈 — wave 2 에서 구현할 자리표시자 화면.
 * TODO: 히어로(추천 3권 /books/featured/), 인기 도서(/books/top/), 인기 스레드(/threads/top/), For You(로그인 시)
 */
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'
</script>

<template>
  <PageShell>
    <PageHeader title="홈" description="읽을수록 성장하는 독서 정원" />
    <EmptyState
      icon="🌱"
      title="준비 중이에요"
      description="새 단장을 마치는 대로 이 화면이 열립니다."
    />
  </PageShell>
</template>
