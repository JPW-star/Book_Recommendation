<script setup>
/**
 * 도서 상세 — wave 2 에서 구현할 자리표시자 화면.
 * TODO: 서재·별점(PUT /books/:id/shelf/), 비슷한 책, 이 책의 스레드 목록
 */
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'

defineProps({
  id: { type: Number, required: true },
})
</script>

<template>
  <PageShell>
    <PageHeader title="도서 상세" />
    <EmptyState
      icon="🌱"
      title="준비 중이에요"
      description="새 단장을 마치는 대로 이 화면이 열립니다."
    />
  </PageShell>
</template>
