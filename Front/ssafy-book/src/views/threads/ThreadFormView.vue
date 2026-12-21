<script setup>
/**
 * 스레드 작성 — wave 2 에서 구현할 자리표시자 화면.
 * TODO: 작성/수정 폼(FormField) + useUnsavedChangesGuard
 */
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'

defineProps({
  /** 새 글: /books/:id/threads/new */
  bookId: { type: Number, default: null },
  /** 수정: /threads/:id/edit */
  threadId: { type: Number, default: null },
  mode: { type: String, default: 'create' },
})
</script>

<template>
  <PageShell>
    <PageHeader title="스레드 작성" />
    <EmptyState
      icon="🌱"
      title="준비 중이에요"
      description="새 단장을 마치는 대로 이 화면이 열립니다."
    />
  </PageShell>
</template>
