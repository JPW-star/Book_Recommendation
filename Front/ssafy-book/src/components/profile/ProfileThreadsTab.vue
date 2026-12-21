<script setup>
/**
 * 기록 탭 — 사용자가 쓴 스레드(GET /users/{username}/threads/), 무한 스크롤.
 * Props: username(필수), isMe(빈 목록 안내 문구·버튼)
 * username 이 바뀌면 부모가 :key 로 새로 만든다.
 */
import { reactive } from 'vue'

import { getUserThreads } from '@/api/users'
import { usePaginatedList } from '@/composables/usePaginatedList'
import BaseButton from '@/components/common/BaseButton.vue'
import ThreadCard from '@/components/thread/ThreadCard.vue'
import AsyncListState from './AsyncListState.vue'

const props = defineProps({
  username: { type: String, required: true },
  isMe: { type: Boolean, default: false },
})

const list = reactive(
  usePaginatedList((params, config) => getUserThreads(props.username, params, config)),
)
</script>

<template>
  <AsyncListState
    :list="list"
    loading-label="기록을 불러오는 중"
    error-title="기록을 불러오지 못했어요"
    empty-icon="✍️"
    :empty-title="isMe ? '아직 남긴 기록이 없어요' : '아직 공개된 기록이 없어요'"
    :empty-description="isMe ? '읽은 책에 대한 생각을 첫 기록으로 남겨 보세요.' : ''"
    end-text="모든 기록을 불러왔어요"
    :skeleton-count="3"
    skeleton-height="160px"
  >
    <template #default="{ items }">
      <ul class="threads-tab list-reset">
        <li v-for="thread in items" :key="thread.id">
          <ThreadCard :thread="thread" :show-author="false" />
        </li>
      </ul>
    </template>
    <template v-if="isMe" #empty-action>
      <BaseButton :to="{ name: 'books' }">기록할 책 고르기</BaseButton>
    </template>
  </AsyncListState>
</template>

<style scoped>
.threads-tab {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  margin: 0;
}
</style>
