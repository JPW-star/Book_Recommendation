<script setup>
/** TrendingThreadsSection — '지금 뜨는 이야기' (GET /threads/top/, 최근 30일 좋아요 상위 5개). */
import { computed } from 'vue'

import { getTopThreads } from '@/api/threads'
import { useAsync } from '@/composables/useAsync'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import ThreadCard from '@/components/thread/ThreadCard.vue'
import HomeSection from './HomeSection.vue'

const { data, error, loading, execute } = useAsync(getTopThreads, {
  immediate: true,
  initialData: [],
})

const threads = computed(() =>
  Array.isArray(data.value) ? data.value : (data.value?.results ?? []),
)
</script>

<template>
  <HomeSection
    eyebrow="Community"
    title="지금 뜨는 이야기"
    description="최근 한 달 동안 가장 많은 공감을 받은 독서 기록이에요."
    :more-to="{ name: 'threads' }"
    more-label="커뮤니티 가기"
  >
    <EmptyState
      v-if="error"
      tone="error"
      icon="⚠️"
      title="이야기를 불러오지 못했어요"
      :description="error.message"
      :heading-level="3"
      compact
    >
      <template #action>
        <BaseButton variant="secondary" size="sm" @click="execute()">다시 시도</BaseButton>
      </template>
    </EmptyState>
    <div v-else-if="loading && !threads.length" class="threads" aria-busy="true">
      <Skeleton v-for="n in 4" :key="n" height="148px" radius="lg" />
    </div>
    <EmptyState
      v-else-if="!threads.length"
      icon="✍️"
      title="아직 뜨는 이야기가 없어요"
      description="읽은 책에 대한 첫 기록을 남겨 보세요."
      :heading-level="3"
      compact
    >
      <template #action>
        <BaseButton variant="secondary" size="sm" :to="{ name: 'threads' }">
          커뮤니티 둘러보기
        </BaseButton>
      </template>
    </EmptyState>
    <ol v-else class="threads">
      <li v-for="thread in threads" :key="thread.id">
        <ThreadCard :thread="thread" variant="compact" />
      </li>
    </ol>
  </HomeSection>
</template>

<style scoped>
.threads {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: var(--sp-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.threads > li {
  display: flex;
}

.threads > li > * {
  flex: 1;
}

@media (max-width: 480px) {
  .threads {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
