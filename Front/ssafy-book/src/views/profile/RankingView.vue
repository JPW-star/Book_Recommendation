<script setup>
/**
 * 랭킹 (GET /users/ranking/ — reputation 내림차순, 페이지네이션).
 * 1페이지는 1~3위 시상대 + 나머지 목록, 이후 페이지는 목록만. 페이지는 ?page= 와 동기화하고 내 항목을 강조한다.
 * 옆(1024px 이상) 또는 아래에 내 정원 카드와 랭크 안내.
 */
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { getRanking } from '@/api/users'
import { usePaginatedList } from '@/composables/usePaginatedList'
import { useAuthStore } from '@/stores/auth'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import Pagination from '@/components/common/Pagination.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import PageShell from '@/components/layout/PageShell.vue'
import MyRankCard from '@/components/ranking/MyRankCard.vue'
import RankGuideCard from '@/components/ranking/RankGuideCard.vue'
import RankingList from '@/components/ranking/RankingList.vue'
import RankingPodium from '@/components/ranking/RankingPodium.vue'

const PAGE_SIZE = 20

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const queryPage = computed(() => Math.max(1, Number.parseInt(route.query.page, 10) || 1))
const page = ref(queryPage.value)

const list = usePaginatedList(getRanking, {
  mode: 'replace',
  pageSize: PAGE_SIZE,
  initialPage: queryPage.value,
})

watch(queryPage, (next) => {
  page.value = next
  if (next !== list.page.value) list.goTo(next)
})

function changePage(next) {
  router.push({ query: { ...route.query, page: next > 1 ? String(next) : undefined } })
  window.scrollTo({ top: 0 })
}

const entries = computed(() => {
  const offset = (Math.max(1, list.page.value) - 1) * PAGE_SIZE
  return list.items.value.map((user, index) => ({ user, position: offset + index + 1 }))
})
const isFirstPage = computed(() => list.page.value <= 1)
const podium = computed(() => (isFirstPage.value ? entries.value.slice(0, 3) : []))
const rest = computed(() => (isFirstPage.value ? entries.value.slice(3) : entries.value))
const meUsername = computed(() => auth.username ?? '')
const outOfRange = computed(() => list.error.value?.status === 404 && page.value > 1)
</script>

<template>
  <PageShell>
    <PageHeader
      eyebrow="Leaderboard"
      title="정원사 랭킹"
      description="기록하고, 이야기 나누고, 매일 찾아온 만큼 정원이 자라요."
    />

    <div class="ranking">
      <section
        class="ranking__main"
        aria-labelledby="ranking-heading"
        :aria-busy="list.loading.value ? 'true' : 'false'"
      >
        <h2 id="ranking-heading" class="sr-only">
          순위 목록{{ list.page.value > 1 ? ` (${list.page.value}페이지)` : '' }}
        </h2>

        <div v-if="list.loading.value && !list.items.value.length" class="ranking__skeleton">
          <div class="ranking__skeleton-podium">
            <Skeleton v-for="i in 3" :key="i" height="220px" radius="lg" />
          </div>
          <Skeleton v-for="i in 6" :key="`row-${i}`" height="56px" />
        </div>

        <EmptyState
          v-else-if="list.error.value"
          tone="error"
          icon="🥀"
          :title="outOfRange ? '없는 페이지예요' : '랭킹을 불러오지 못했어요'"
          :description="
            outOfRange ? '랭킹 첫 페이지에서 다시 살펴볼까요?' : list.error.value.message
          "
        >
          <template #action>
            <BaseButton v-if="outOfRange" @click="changePage(1)">첫 페이지로</BaseButton>
            <BaseButton v-else @click="list.retry()">다시 시도</BaseButton>
          </template>
        </EmptyState>

        <EmptyState
          v-else-if="list.isEmpty.value"
          icon="🌱"
          title="아직 랭킹이 비어 있어요"
          description="첫 기록을 남기고 정원사 랭킹의 첫 줄을 차지해 보세요."
        >
          <template #action>
            <BaseButton :to="{ name: 'books' }">기록할 책 고르기</BaseButton>
          </template>
        </EmptyState>

        <template v-else>
          <RankingPodium v-if="podium.length" :entries="podium" :me-username="meUsername" />
          <RankingList
            v-if="rest.length"
            class="ranking__list"
            :entries="rest"
            :me-username="meUsername"
          />
          <Pagination
            v-if="list.totalPages.value > 1"
            v-model="page"
            class="ranking__pagination"
            :total-pages="list.totalPages.value"
            aria-label="랭킹 페이지"
            @change="changePage"
          />
        </template>
      </section>

      <aside class="ranking__aside" aria-label="내 랭크와 안내">
        <MyRankCard />
        <RankGuideCard />
      </aside>
    </div>
  </PageShell>
</template>

<style scoped>
.ranking {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
  align-items: start;
  gap: var(--sp-8);
  margin-top: var(--sp-8);
}

.ranking__main {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
  min-width: 0;
}

.ranking__aside {
  position: sticky;
  top: calc(var(--header-h) + var(--sp-6));
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
}

.ranking__skeleton {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
}

.ranking__skeleton-podium {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--sp-4);
  margin-bottom: var(--sp-4);
}

.ranking__pagination {
  align-self: center;
}

@media (max-width: 1024px) {
  .ranking {
    grid-template-columns: 1fr;
  }

  .ranking__aside {
    position: static;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 768px) {
  .ranking {
    gap: var(--sp-6);
    margin-top: var(--sp-6);
  }

  .ranking__aside {
    grid-template-columns: 1fr;
  }

  .ranking__skeleton-podium {
    grid-template-columns: 1fr;
  }
}
</style>
