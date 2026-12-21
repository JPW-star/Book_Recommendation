<script setup>
/**
 * 도서 둘러보기 (/books?q=&category=&ordering=) — 기존 카테고리·검색·베스트셀러 화면을 하나로 합쳤다.
 *
 * URL 쿼리가 유일한 상태다(browseQuery.js). 그래서 뒤로·앞으로 가기, 새로고침, 링크 공유가 그대로 동작한다.
 * - 검색어: 입력 후 300ms 뒤 router.replace (기록을 쌓지 않음). Enter 는 즉시 반영.
 * - 카테고리·정렬: router.push (뒤로 가기로 되돌릴 수 있음). 입력 중인 검색어도 함께 반영한다.
 * - 목록: BrowseResults 가 params 변화에 맞춰 다시 불러온다(서버 검색·필터·정렬, 무한 스크롤).
 */
import { computed, onBeforeUnmount, ref, shallowRef, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useDocumentTitle } from '@/composables/useDocumentTitle'
import { useBookStore } from '@/stores/books'
import { normalizeError } from '@/api/http'
import { BOOK_ORDERING } from '@/utils/constants'
import FormField from '@/components/common/FormField.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import PageShell from '@/components/layout/PageShell.vue'
import BrowseResults from '@/components/books/BrowseResults.vue'
import BrowseSearchForm from '@/components/books/BrowseSearchForm.vue'
import CategoryFilter from '@/components/books/CategoryFilter.vue'
import {
  SEARCH_DEBOUNCE_MS,
  describeBrowse,
  isFiltered,
  nextBrowseQuery,
  normalizeSearch,
  parseBrowseQuery,
  toApiParams,
} from '@/components/books/browseQuery'

const route = useRoute()
const router = useRouter()
const bookStore = useBookStore()

/* ---------- 카테고리 ---------- */
const categoriesLoading = ref(false)
const categoriesError = shallowRef(null)

async function loadCategories() {
  categoriesLoading.value = true
  categoriesError.value = null
  try {
    await bookStore.fetchCategories()
  } catch (e) {
    categoriesError.value = normalizeError(e)
  } finally {
    categoriesLoading.value = false
  }
}
loadCategories()

/* ---------- URL ↔ 상태 ---------- */
// 다른 화면으로 떠나는 순간 빈 쿼리로 다시 불러오지 않도록 /books 에 있을 때만 따라간다.
const routeQuery = shallowRef(route.query)
watch(
  () => route.query,
  (query) => {
    if (route.name === 'books') routeQuery.value = query
  },
)

const state = computed(() => parseBrowseQuery(routeQuery.value))
const apiParams = computed(() => toApiParams(state.value))
const filtered = computed(() => isFiltered(state.value))
const category = computed(() =>
  state.value.category ? bookStore.getCategory(state.value.category) : null,
)

const title = computed(() => describeBrowse(state.value, category.value?.name))
const description = computed(() =>
  state.value.q
    ? '제목·저자·출판사에서 찾은 책이에요.'
    : '카테고리와 정렬로 마음에 드는 책을 찾아보세요.',
)
useDocumentTitle(title)

/* ---------- 검색어 입력 ---------- */
const searchText = ref(state.value.q)
let timer = null
let lastCommitted = state.value.q

function navigate(patch, { replace = false } = {}) {
  clearTimeout(timer)
  timer = null
  const query = nextBrowseQuery(state.value, { q: searchText.value, ...patch })
  lastCommitted = normalizeSearch(patch.q ?? searchText.value)
  if (!query) return
  router[replace ? 'replace' : 'push']({ name: 'books', query })
}

function onSearchInput(value) {
  searchText.value = value
  clearTimeout(timer)
  timer = setTimeout(() => navigate({}, { replace: true }), SEARCH_DEBOUNCE_MS)
}

const commitSearch = () => navigate({}, { replace: true })

function clearSearch() {
  searchText.value = ''
  navigate({ q: '' }, { replace: true })
}

// 뒤로·앞으로 가기 등 바깥에서 검색어가 바뀌면 입력창도 맞춘다(입력 중이거나 방금 보낸 값이면 그대로 둔다).
watch(
  () => state.value.q,
  (q) => {
    if (timer || q === lastCommitted) return
    lastCommitted = q
    if (normalizeSearch(searchText.value) !== q) searchText.value = q
  },
)

onBeforeUnmount(() => clearTimeout(timer))

/* ---------- 필터 ---------- */
const onCategory = (id) => navigate({ category: id })
const onOrdering = (ordering) => navigate({ ordering })

function resetFilters() {
  searchText.value = ''
  navigate({ q: '', category: null, ordering: null })
}
</script>

<template>
  <PageShell>
    <PageHeader eyebrow="도서" :title="title" :description="description">
      <div class="browse__controls">
        <BrowseSearchForm
          :model-value="searchText"
          @update:model-value="onSearchInput"
          @submit="commitSearch"
          @clear="clearSearch"
        />
        <FormField
          class="browse__ordering"
          as="select"
          label="정렬"
          hide-label
          :model-value="state.ordering"
          :options="BOOK_ORDERING"
          @update:model-value="onOrdering"
        />
      </div>
      <CategoryFilter
        :model-value="state.category"
        :categories="bookStore.categories"
        :loading="categoriesLoading"
        :error="categoriesError"
        @update:model-value="onCategory"
        @retry="loadCategories"
      />
    </PageHeader>

    <BrowseResults :params="apiParams" :filtered="filtered" @reset="resetFilters" />
  </PageShell>
</template>

<style scoped>
.browse__controls {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
}

.browse__ordering {
  flex: 0 0 180px;
}

.browse__ordering :deep(.field__control) {
  height: 48px;
}

@media (max-width: 480px) {
  .browse__controls {
    flex-direction: column;
    align-items: stretch;
  }

  .browse__ordering {
    flex-basis: auto;
  }
}
</style>
