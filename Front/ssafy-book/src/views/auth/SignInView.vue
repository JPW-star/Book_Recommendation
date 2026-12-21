<script setup>
/**
 * 로그인 — wave 2 에서 구현할 자리표시자 화면.
 * TODO: 아이디/비밀번호 + useGoogleSignIn, 성공 시 safeRedirect(route.query.redirect)
 */
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'
</script>

<template>
  <PageShell>
    <PageHeader title="로그인" />
    <EmptyState
      icon="🌱"
      title="준비 중이에요"
      description="새 단장을 마치는 대로 이 화면이 열립니다."
    />
  </PageShell>
</template>
