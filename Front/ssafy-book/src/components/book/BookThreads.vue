<script setup>
/**
 * BookThreads — '이 책의 이야기' 섹션: GET /threads/?book={id} (페이지 번호 이동) + '기록 남기기'.
 * 페이지를 바꾸면 섹션 제목으로 포커스·스크롤을 옮긴다. bookId 가 바뀌면 1페이지부터 다시 불러온다.
 *
 * Props
 * - bookId (필수)
 */
import { computed, nextTick, ref, useId, watch } from 'vue'
import { useRouter } from 'vue-router'

import { listThreads } from '@/api/threads'
import { usePaginatedList } from '@/composables/usePaginatedList'
import { useRequireAuth } from '@/composables/useRequireAuth'
import { formatNumber } from '@/utils/format'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import Pagination from '@/components/common/Pagination.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import ThreadCard from '@/components/thread/ThreadCard.vue'

const props = defineProps({
  bookId: { type: Number, required: true },
})

const PAGE_SIZE = 10

const router = useRouter()
const { requireAuth } = useRequireAuth()

const headingId = `book-threads-${useId()}`
const heading = ref(null)
const page = ref(1)

const list = usePaginatedList(listThreads, {
  params: () => ({ book: props.bookId }),
  mode: 'replace',
  pageSize: PAGE_SIZE,
})
const { items, count, loading, error, loaded, totalPages } = list

const initialLoading = computed(() => loading.value && !items.value.length)

watch(
  () => props.bookId,
  () => (page.value = 1),
)

async function onPageChange(next) {
  await list.goTo(next)
  page.value = list.page.value || next
  await nextTick()
  heading.value?.scrollIntoView?.({ block: 'start' })
  heading.value?.focus({ preventScroll: true })
}

function write() {
  if (!requireAuth('기록을 남기려면 로그인이 필요해요.')) return
  router.push({ name: 'threadCreate', params: { id: props.bookId } })
}
</script>

<template>
  <section
    class="book-threads"
    :aria-labelledby="headingId"
    :aria-busy="loading ? 'true' : undefined"
  >
    <div class="book-threads__head">
      <h2 :id="headingId" ref="heading" class="book-threads__title" tabindex="-1">
        이 책의 이야기
        <span v-if="loaded" class="book-threads__count">
          {{ formatNumber(count) }}<span class="sr-only">개</span>
        </span>
      </h2>
      <BaseButton size="sm" @click="write">
        <template #icon><AppIcon name="edit" :size="16" /></template>
        기록 남기기
      </BaseButton>
    </div>

    <div v-if="initialLoading" class="book-threads__list" aria-hidden="true">
      <Skeleton v-for="n in 3" :key="n" height="132px" radius="lg" />
    </div>
    <EmptyState
      v-else-if="error && !items.length"
      tone="error"
      icon="⚠️"
      title="이야기를 불러오지 못했어요"
      :description="error.message"
      :heading-level="3"
      compact
    >
      <template #action>
        <BaseButton variant="secondary" size="sm" @click="list.retry">다시 시도</BaseButton>
      </template>
    </EmptyState>
    <EmptyState
      v-else-if="loaded && !items.length"
      icon="✍️"
      title="아직 이 책의 이야기가 없어요"
      description="읽으며 떠오른 생각을 가장 먼저 남겨 보세요."
      :heading-level="3"
      compact
    >
      <template #action>
        <BaseButton size="sm" @click="write">첫 기록 남기기</BaseButton>
      </template>
    </EmptyState>
    <template v-else>
      <p v-if="error" class="book-threads__error" role="alert">
        {{ error.message }}
        <BaseButton variant="secondary" size="sm" @click="list.retry">다시 시도</BaseButton>
      </p>
      <ul class="book-threads__list" :class="{ 'is-loading': loading }">
        <li v-for="thread in items" :key="thread.id">
          <ThreadCard :thread="thread" :show-book="false" />
        </li>
      </ul>
      <Pagination
        v-if="totalPages > 1"
        v-model="page"
        :total-pages="totalPages"
        aria-label="이 책의 이야기 페이지"
        @change="onPageChange"
      />
    </template>
  </section>
</template>

<style scoped>
.book-threads {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.book-threads__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--sp-3);
}

.book-threads__title {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-2);
  font-size: var(--fs-20);
  color: var(--text-strong);
  scroll-margin-top: calc(var(--header-h) + var(--sp-4));
}

.book-threads__count {
  padding: 0 var(--sp-2);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-700);
  background: var(--garden-50);
  border-radius: var(--radius-pill);
}

.book-threads__list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-3);
  margin: 0;
  padding: 0;
  list-style: none;
  transition: opacity var(--dur-fast) var(--ease);
}

.book-threads__list.is-loading {
  opacity: 0.6;
}

.book-threads__error {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-3);
  font-size: var(--fs-14);
  color: var(--danger-strong);
}
</style>
