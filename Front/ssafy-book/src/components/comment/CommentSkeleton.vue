<script setup>
/** CommentSkeleton — 댓글 목록 로딩 자리표시자. 안내 문구는 sr-only 로 함께 둔다. */
import Skeleton from '@/components/common/Skeleton.vue'

defineProps({
  count: { type: Number, default: 2 },
})
</script>

<template>
  <div class="comment-skeleton" aria-busy="true">
    <span class="sr-only" role="status">댓글을 불러오는 중</span>
    <div v-for="n in count" :key="n" class="comment-skeleton__item" aria-hidden="true">
      <Skeleton variant="circle" height="32px" />
      <Skeleton variant="text" :lines="2" />
    </div>
  </div>
</template>

<style scoped>
.comment-skeleton {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.comment-skeleton__item {
  display: flex;
  gap: var(--sp-3);
}
</style>
