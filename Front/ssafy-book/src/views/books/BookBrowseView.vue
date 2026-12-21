<script setup>
/**
 * 도서 둘러보기 — wave 2 에서 구현할 자리표시자 화면.
 * TODO: ?q, category, ordering 쿼리 동기화 + 무한 스크롤(usePaginatedList + useInfiniteScroll)
 */
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'
</script>

<template>
  <PageShell>
    <PageHeader title="도서 둘러보기" description="카테고리·검색·정렬로 책을 찾아보세요." />
    <EmptyState
      icon="🌱"
      title="준비 중이에요"
      description="새 단장을 마치는 대로 이 화면이 열립니다."
    />
  </PageShell>
</template>
