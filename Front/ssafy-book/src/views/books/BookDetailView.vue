<script setup>
/**
 * 도서 상세 (/books/:id) — 서지 정보, 내 서재·별점, 책 소개, 별점 분포, 비슷한 책, 이 책의 이야기.
 *
 * - id prop 이 바뀌면(비슷한 책으로 이동) 모든 섹션을 다시 불러온다.
 * - 내 서재를 바꾸면 집계값(서재 수·별점 평균·분포)을 다시 요청하지 않고 즉시 보정한다(applyShelfDelta).
 * - 로그인 상태가 바뀌면 my_shelf 를 위해 조용히 다시 불러온다.
 * - API 404 → '책을 찾을 수 없어요'.
 */
import { computed, ref, shallowRef, watch } from 'vue'

import { getBook } from '@/api/books'
import { useAsync } from '@/composables/useAsync'
import { useDocumentTitle } from '@/composables/useDocumentTitle'
import { useAuthStore } from '@/stores/auth'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import Spinner from '@/components/common/Spinner.vue'
import PageShell from '@/components/layout/PageShell.vue'
import BookDescription from '@/components/book/BookDescription.vue'
import BookDetailHeader from '@/components/book/BookDetailHeader.vue'
import BookDetailSkeleton from '@/components/book/BookDetailSkeleton.vue'
import BookThreads from '@/components/book/BookThreads.vue'
import RatingDistribution from '@/components/book/RatingDistribution.vue'
import SimilarBooks from '@/components/book/SimilarBooks.vue'
import { applyShelfDelta } from '@/components/book/bookStats'
import ShelfControl from '@/components/shelf/ShelfControl.vue'

const props = defineProps({
  id: { type: Number, required: true },
})

const auth = useAuthStore()

const { data: book, error, loading, execute, reset } = useAsync((id) => getBook(id))

/** 화면에 보이는 내 서재 항목(ShelfControl 이 알려 준다) */
const myShelf = shallowRef(null)
/** 새 BookDetail 을 받을 때마다 ShelfControl 을 새로 만든다 */
const shelfKey = ref(0)

watch(book, (value) => {
  myShelf.value = value?.my_shelf ?? null
  shelfKey.value += 1
})

watch(
  () => props.id,
  (id) => {
    reset()
    execute(id)
  },
  { immediate: true },
)

watch(
  () => auth.isLoggedIn,
  () => {
    if (book.value) execute(props.id)
  },
)

const notFound = computed(() => error.value?.status === 404)
const displayBook = computed(() =>
  applyShelfDelta(book.value, book.value?.my_shelf ?? null, myShelf.value),
)

useDocumentTitle(() => (notFound.value ? '책을 찾을 수 없음' : book.value?.title))
</script>

<template>
  <PageShell>
    <EmptyState
      v-if="notFound"
      icon="📕"
      title="책을 찾을 수 없어요"
      description="주소가 잘못되었거나 더 이상 제공되지 않는 책이에요."
      :heading-level="1"
    >
      <template #action>
        <BaseButton :to="{ name: 'books' }">다른 책 둘러보기</BaseButton>
      </template>
    </EmptyState>

    <div v-else class="detail">
      <div v-if="!book && loading" aria-busy="true">
        <Spinner class="sr-only" label="도서 정보를 불러오는 중" />
        <BookDetailSkeleton />
      </div>
      <EmptyState
        v-else-if="!book && error"
        tone="error"
        icon="⚠️"
        title="도서 정보를 불러오지 못했어요"
        :description="error.message"
        :heading-level="1"
      >
        <template #action>
          <BaseButton variant="secondary" @click="execute(id)">다시 시도</BaseButton>
        </template>
      </EmptyState>
      <template v-else-if="displayBook">
        <BookDetailHeader :book="displayBook">
          <template #aside>
            <ShelfControl
              :key="shelfKey"
              :book-id="displayBook.id"
              :initial-entry="book.my_shelf ?? null"
              @change="myShelf = $event"
            />
          </template>
        </BookDetailHeader>

        <div class="detail__about">
          <BookDescription :text="displayBook.description" />
          <RatingDistribution
            :distribution="displayBook.rating_distribution"
            :count="Number(displayBook.rating_count) || 0"
            :avg="displayBook.rating_avg"
          />
        </div>
      </template>

      <SimilarBooks :book-id="id" />
      <BookThreads :book-id="id" />
    </div>
  </PageShell>
</template>

<style scoped>
.detail {
  display: flex;
  flex-direction: column;
  gap: var(--sp-12);
}

.detail__about {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr);
  gap: var(--sp-10);
  align-items: start;
  padding-top: var(--sp-10);
  border-top: 1px solid var(--border);
}

@media (max-width: 1024px) {
  .detail__about {
    grid-template-columns: minmax(0, 1fr);
    gap: var(--sp-8);
  }
}

@media (max-width: 768px) {
  .detail {
    gap: var(--sp-10);
  }
}
</style>
