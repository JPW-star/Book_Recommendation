<script setup>
/**
 * ListFooter — usePaginatedList(append) 목록의 끝부분.
 * 무한 스크롤 sentinel(또는 manual 이면 '더 보기' 버튼), 이어 불러오는 중 스피너, 이어 불러오기 실패 시 재시도, 끝 안내.
 *
 * Props
 * - list (필수): reactive(usePaginatedList(...)) — ref 가 풀린 상태로 넘긴다
 * - manual: true 면 자동으로 불러오지 않고 '더 보기' 버튼을 보여 준다(모달 안 등)
 * - endText: 마지막 페이지까지 불러왔을 때 안내 문구(없으면 표시 안 함)
 */
import { ref } from 'vue'

import { useInfiniteScroll } from '@/composables/useInfiniteScroll'
import BaseButton from '@/components/common/BaseButton.vue'
import Spinner from '@/components/common/Spinner.vue'

const props = defineProps({
  list: { type: Object, required: true },
  manual: { type: Boolean, default: false },
  endText: { type: String, default: '' },
})

const sentinel = ref(null)

useInfiniteScroll(sentinel, () => props.list.loadMore(), {
  enabled: () => !props.manual && props.list.loaded && props.list.hasMore && !props.list.error,
})
</script>

<template>
  <div class="list-footer">
    <div v-if="!manual" ref="sentinel" class="list-footer__sentinel" aria-hidden="true" />
    <Spinner v-if="list.loading" size="sm" label="더 불러오는 중" centered />
    <div v-else-if="list.error" class="list-footer__error" role="alert">
      <p>{{ list.error.message }}</p>
      <BaseButton size="sm" variant="secondary" @click="list.retry()">다시 시도</BaseButton>
    </div>
    <BaseButton
      v-else-if="manual && list.hasMore"
      variant="subtle"
      size="sm"
      block
      @click="list.loadMore()"
    >
      더 보기
    </BaseButton>
    <p v-else-if="endText && !list.hasMore" class="list-footer__end">{{ endText }}</p>
  </div>
</template>

<style scoped>
.list-footer {
  margin-top: var(--sp-4);
}

.list-footer__sentinel {
  height: 1px;
}

.list-footer__error {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: var(--sp-3);
  padding: var(--sp-4);
  font-size: var(--fs-14);
  color: var(--danger-strong);
  background: var(--danger-soft);
  border-radius: var(--radius-md);
}

.list-footer__end {
  padding: var(--sp-4) 0;
  font-size: var(--fs-14);
  color: var(--text-muted);
  text-align: center;
}
</style>
