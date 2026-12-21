<script setup>
/**
 * AI 추천 — wave 2 에서 구현할 자리표시자 화면.
 * TODO: 추천 폼 + 결과 + 기록 탭 + 피드백, For You 섹션
 */
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'
</script>

<template>
  <PageShell>
    <PageHeader title="AI 추천" description="취향과 기분에 맞는 책을 추천해 드려요." />
    <EmptyState
      icon="🌱"
      title="준비 중이에요"
      description="새 단장을 마치는 대로 이 화면이 열립니다."
    />
  </PageShell>
</template>
