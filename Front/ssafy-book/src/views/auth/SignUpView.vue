<script setup>
/**
 * 회원가입 — wave 2 에서 구현할 자리표시자 화면.
 * TODO: 가입 폼 + useGoogleSignIn(text: signup_with)
 */
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'
</script>

<template>
  <PageShell>
    <PageHeader title="회원가입" />
    <EmptyState
      icon="🌱"
      title="준비 중이에요"
      description="새 단장을 마치는 대로 이 화면이 열립니다."
    />
  </PageShell>
</template>
