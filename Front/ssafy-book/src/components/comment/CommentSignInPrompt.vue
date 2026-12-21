<script setup>
/** CommentSignInPrompt — 비로그인 사용자에게 댓글 입력창 대신 보여 주는 로그인 안내(로그인 후 이 페이지로 돌아온다). */
import { useRoute } from 'vue-router'

import BaseButton from '@/components/common/BaseButton.vue'

const route = useRoute()
</script>

<template>
  <div class="comment-signin">
    <p>로그인하면 댓글로 생각을 나눌 수 있어요.</p>
    <BaseButton size="sm" :to="{ name: 'signin', query: { redirect: route.fullPath } }">
      로그인
    </BaseButton>
  </div>
</template>

<style scoped>
.comment-signin {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp-3);
  padding: var(--sp-4);
  color: var(--text);
  background: var(--warm-100);
  border-radius: var(--radius-md);
}
</style>
