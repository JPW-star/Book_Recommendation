<script setup>
/**
 * ThreadCardSkeleton — ThreadCard(feed) 모양의 로딩 자리표시자. 장식용(aria-hidden)이고
 * 로딩 안내는 부모 목록의 aria-busy 가 맡는다.
 */
import Skeleton from '@/components/common/Skeleton.vue'
</script>

<template>
  <div class="thread-skeleton" aria-hidden="true">
    <div class="thread-skeleton__header">
      <Skeleton variant="circle" height="32px" />
      <Skeleton variant="text" width="96px" />
      <Skeleton variant="text" width="48px" class="thread-skeleton__time" />
    </div>
    <div class="thread-skeleton__main">
      <div class="thread-skeleton__text">
        <Skeleton variant="text" height="1.3em" width="70%" />
        <Skeleton variant="text" :lines="3" />
      </div>
      <Skeleton class="thread-skeleton__book" height="72px" radius="md" />
    </div>
    <div class="thread-skeleton__footer">
      <Skeleton variant="text" width="40px" />
      <Skeleton variant="text" width="40px" />
    </div>
  </div>
</template>

<style scoped>
.thread-skeleton {
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
  padding: var(--sp-5);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
}

.thread-skeleton__header,
.thread-skeleton__footer {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
}

.thread-skeleton__time {
  margin-left: auto;
}

.thread-skeleton__main {
  display: flex;
  gap: var(--sp-4);
}

.thread-skeleton__text {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
}

.thread-skeleton__book {
  width: 200px;
  flex-shrink: 0;
}

@media (max-width: 768px) {
  .thread-skeleton {
    padding: var(--sp-4);
  }

  .thread-skeleton__book {
    display: none;
  }
}
</style>
