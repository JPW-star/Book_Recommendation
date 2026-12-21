<script setup>
/**
 * 커뮤니티 피드 (/threads) — 탭: 최신 / 인기 / 팔로잉, 검색. 탭과 검색어는 URL(?tab=, ?search=)과 동기화된다.
 * 팔로잉 탭은 로그인이 필요하다. 로그아웃 상태에서는 API 를 부르지 않고 로그인 안내를 보여 준다.
 */
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { listThreads } from '@/api/threads'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import Spinner from '@/components/common/Spinner.vue'
import TabNav from '@/components/common/TabNav.vue'
import PageShell from '@/components/layout/PageShell.vue'
import ThreadCard from '@/components/thread/ThreadCard.vue'
import ThreadCardSkeleton from '@/components/thread/ThreadCardSkeleton.vue'
import ThreadFeedSearch from '@/components/thread/ThreadFeedSearch.vue'
import {
  DEFAULT_FEED_TAB,
  FEED_TABS,
  buildFeedParams,
  getFeedEmptyCopy,
  resolveFeedTab,
} from '@/components/thread/threadFeed'
import { useInfiniteScroll } from '@/composables/useInfiniteScroll'
import { usePaginatedList } from '@/composables/usePaginatedList'
import { useAuthStore } from '@/stores/auth'

const ID_PREFIX = 'thread-feed'
const EMPTY_PAGE = Object.freeze({ count: 0, next: null, previous: null, results: [] })

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const tab = computed({
  get: () => resolveFeedTab(route.query.tab),
  set: (value) => updateQuery({ tab: value === DEFAULT_FEED_TAB ? undefined : value }),
})
const search = computed(() =>
  typeof route.query.search === 'string' ? route.query.search.trim() : '',
)
const needsSignIn = computed(() => tab.value === 'following' && !auth.isLoggedIn)

function updateQuery(patch) {
  const query = { ...route.query, ...patch }
  Object.keys(query).forEach((key) => query[key] === undefined && delete query[key])
  router.replace({ query })
}

const params = computed(() => buildFeedParams(tab.value, search.value))

const list = usePaginatedList(
  (query, config) =>
    query.feed === 'following' && !auth.isLoggedIn
      ? Promise.resolve(EMPTY_PAGE)
      : listThreads(query, config),
  { params },
)

const sentinel = ref(null)
useInfiniteScroll(sentinel, list.loadMore, {
  enabled: () => !needsSignIn.value && list.loaded.value && list.hasMore.value && !list.error.value,
})

const firstLoading = computed(() => list.loading.value && list.items.value.length === 0)
const signInTo = computed(() => ({ name: 'signin', query: { redirect: route.fullPath } }))

const emptyCopy = computed(() => getFeedEmptyCopy(tab.value, search.value))
</script>

<template>
  <PageShell>
    <PageHeader
      eyebrow="커뮤니티"
      title="독서 스레드"
      description="다른 독자들이 남긴 독서 기록을 만나 보세요."
    >
      <template #actions>
        <BaseButton variant="secondary" :to="{ name: 'books' }">
          <template #icon><AppIcon name="edit" :size="18" /></template>
          책 고르고 기록 남기기
        </BaseButton>
      </template>
      <div class="feed__toolbar">
        <TabNav v-model="tab" :tabs="FEED_TABS" aria-label="스레드 정렬" :id-prefix="ID_PREFIX" />
        <ThreadFeedSearch
          :model-value="search"
          @search="updateQuery({ search: $event || undefined })"
        />
      </div>
    </PageHeader>

    <div
      :id="`${ID_PREFIX}-panel-${tab}`"
      class="feed__panel"
      role="tabpanel"
      :aria-labelledby="`${ID_PREFIX}-tab-${tab}`"
    >
      <EmptyState
        v-if="needsSignIn"
        icon="🔒"
        title="로그인하고 팔로잉 피드를 만나 보세요"
        description="팔로우한 독자들의 새 기록을 한곳에서 볼 수 있어요."
      >
        <template #action>
          <BaseButton :to="signInTo">로그인</BaseButton>
          <BaseButton variant="secondary" :to="{ name: 'signup' }">회원가입</BaseButton>
        </template>
      </EmptyState>

      <EmptyState
        v-else-if="list.error.value && list.items.value.length === 0"
        tone="error"
        icon="🥀"
        title="스레드를 불러오지 못했어요"
        :description="list.error.value.message"
      >
        <template #action>
          <BaseButton variant="secondary" @click="list.retry">다시 시도</BaseButton>
        </template>
      </EmptyState>

      <EmptyState
        v-else-if="list.isEmpty.value"
        :icon="emptyCopy.icon"
        :title="emptyCopy.title"
        :description="emptyCopy.description"
      >
        <template v-if="search" #action>
          <BaseButton variant="secondary" @click="updateQuery({ search: undefined })">
            검색어 지우기
          </BaseButton>
        </template>
      </EmptyState>

      <template v-else>
        <p v-if="list.loaded.value" class="feed__count" aria-live="polite">
          {{ search ? `'${search}' 검색 결과 ` : '' }}스레드 {{ list.count.value }}개
        </p>
        <ul class="feed__list" role="list" :aria-busy="list.loading.value ? 'true' : 'false'">
          <li v-for="thread in list.items.value" :key="thread.id">
            <ThreadCard :thread="thread" />
          </li>
          <template v-if="firstLoading">
            <li v-for="n in 4" :key="`skeleton-${n}`"><ThreadCardSkeleton /></li>
          </template>
        </ul>

        <div v-if="list.error.value" class="feed__more-error" role="alert">
          <span>{{ list.error.value.message }}</span>
          <BaseButton size="sm" variant="secondary" @click="list.retry">다시 시도</BaseButton>
        </div>
        <Spinner v-else-if="list.loading.value && !firstLoading" centered label="더 불러오는 중" />
        <p
          v-else-if="list.loaded.value && !list.hasMore.value && list.items.value.length > 5"
          class="feed__end"
        >
          모든 스레드를 확인했어요 🌿
        </p>
        <div ref="sentinel" class="feed__sentinel" aria-hidden="true" />
      </template>
    </div>
  </PageShell>
</template>

<style scoped>
.feed__toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--sp-4);
  margin-top: var(--sp-6);
}

.feed__panel {
  margin-top: var(--sp-6);
}

.feed__count {
  margin-bottom: var(--sp-3);
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.feed__list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  padding: 0;
  list-style: none;
}

.feed__more-error {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: var(--sp-3);
  margin-top: var(--sp-6);
  padding: var(--sp-4);
  font-size: var(--fs-14);
  color: var(--danger-strong);
  background: var(--danger-soft);
  border-radius: var(--radius-md);
}

.feed__end {
  margin-top: var(--sp-8);
  text-align: center;
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.feed__sentinel {
  height: 1px;
}

@media (max-width: 768px) {
  .feed__toolbar {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
