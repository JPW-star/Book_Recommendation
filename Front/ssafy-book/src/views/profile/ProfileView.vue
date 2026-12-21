<script setup>
/**
 * 프로필 — wave 2 에서 구현할 자리표시자 화면.
 * TODO: 탭: 기록 / 서재 / 배지 / 통계, 팔로워·팔로잉 모달
 */
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'

defineProps({
  username: { type: String, required: true },
})
</script>

<template>
  <PageShell>
    <PageHeader title="프로필" />
    <EmptyState
      icon="🌱"
      title="준비 중이에요"
      description="새 단장을 마치는 대로 이 화면이 열립니다."
    />
  </PageShell>
</template>
