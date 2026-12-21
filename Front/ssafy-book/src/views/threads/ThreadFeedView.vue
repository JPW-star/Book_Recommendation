<script setup>
/**
 * 커뮤니티 — wave 2 에서 구현할 자리표시자 화면.
 * TODO: 탭: 최신 / 인기 / 팔로잉(로그인 필요)
 */
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'
</script>

<template>
  <PageShell>
    <PageHeader title="커뮤니티" description="다른 독자들의 독서 기록을 만나 보세요." />
    <EmptyState
      icon="🌱"
      title="준비 중이에요"
      description="새 단장을 마치는 대로 이 화면이 열립니다."
    />
  </PageShell>
</template>
