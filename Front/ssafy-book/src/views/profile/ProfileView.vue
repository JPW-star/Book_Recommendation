<script setup>
/**
 * 프로필 (/users/:username) — 헤더 카드(랭크 진행도, 팔로우/설정) + 탭(기록 / 서재 / 배지 / 통계, ?tab= 동기화)
 * + 팔로워·팔로잉 모달.
 *
 * 같은 컴포넌트에서 다른 프로필로 이동하면(/users/a → /users/b) username 을 watch 해서 다시 불러오고,
 * 탭 패널은 :key="username" 으로 새로 만들어 이전 사용자의 목록이 남지 않게 한다.
 * 한 번 연 탭은 숨겨 두고(v-show) 다시 열 때 목록·스크롤 위치를 유지한다.
 */
import { computed, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { getUser } from '@/api/users'
import { useAsync } from '@/composables/useAsync'
import { useDocumentTitle } from '@/composables/useDocumentTitle'
import { useAuthStore } from '@/stores/auth'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import TabNav from '@/components/common/TabNav.vue'
import PageShell from '@/components/layout/PageShell.vue'
import FollowListModal from '@/components/profile/FollowListModal.vue'
import ProfileBadgesTab from '@/components/profile/ProfileBadgesTab.vue'
import ProfileHeader from '@/components/profile/ProfileHeader.vue'
import ProfileHeaderSkeleton from '@/components/profile/ProfileHeaderSkeleton.vue'
import ProfileShelfTab from '@/components/profile/ProfileShelfTab.vue'
import ProfileStatsTab from '@/components/profile/ProfileStatsTab.vue'
import ProfileThreadsTab from '@/components/profile/ProfileThreadsTab.vue'
import { useFollowToggle } from '@/components/profile/useFollowToggle'

const props = defineProps({
  username: { type: String, required: true },
})

const TAB_IDS = ['threads', 'shelf', 'badges', 'stats']
const DEFAULT_TAB = 'threads'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const { toggle, isPending } = useFollowToggle()

const { data: user, error, loading, execute, reset } = useAsync((name) => getUser(name))
const followModal = reactive({ open: false, kind: 'followers' })

const isMe = computed(() => Boolean(auth.username) && auth.username === props.username)

/** 내 프로필이면 팔로잉 수는 auth.me(다른 곳에서 팔로우하면 바로 바뀜)를 따른다. */
const headerUser = computed(() => {
  if (!user.value) return null
  if (!isMe.value || typeof auth.me?.followings_count !== 'number') return user.value
  return { ...user.value, followings_count: auth.me.followings_count }
})

const activeTab = computed({
  get: () => (TAB_IDS.includes(route.query.tab) ? route.query.tab : DEFAULT_TAB),
  set: (tab) => {
    router.replace({ query: { ...route.query, tab: tab === DEFAULT_TAB ? undefined : tab } })
  },
})
const visited = ref(new Set([activeTab.value]))
watch(activeTab, (tab) => {
  if (!visited.value.has(tab)) visited.value = new Set([...visited.value, tab])
})

const badges = computed(() => user.value?.badges ?? [])
const tabs = computed(() => [
  { value: 'threads', label: '기록', count: user.value?.threads_count ?? null },
  { value: 'shelf', label: '서재' },
  {
    value: 'badges',
    label: '배지',
    count: badges.value.filter((b) => b.acquired_at).length || null,
  },
  { value: 'stats', label: '통계' },
])
const joinedYear = computed(() => {
  const year = Number(String(user.value?.date_joined ?? '').slice(0, 4))
  return Number.isFinite(year) && year > 0 ? year : null
})

watch(
  () => props.username,
  (name) => {
    followModal.open = false
    visited.value = new Set([activeTab.value])
    reset()
    execute(name)
  },
  { immediate: true },
)

useDocumentTitle(() => (user.value?.username ? `${user.value.username}님의 정원` : null))

function openFollows(kind) {
  followModal.kind = kind
  followModal.open = true
}

function onToggleFollow() {
  const target = user.value
  if (!target) return
  toggle({
    username: target.username,
    following: Boolean(target.is_following),
    followersCount: target.followers_count ?? 0,
    apply: ({ following, followersCount }) => {
      if (user.value?.username !== target.username) return
      user.value = {
        ...user.value,
        is_following: following,
        followers_count: followersCount ?? user.value.followers_count,
      }
    },
  })
}
</script>

<template>
  <PageShell class="profile">
    <ProfileHeaderSkeleton v-if="loading && !user" />

    <EmptyState
      v-else-if="error?.status === 404"
      icon="🍂"
      :heading-level="1"
      title="사용자를 찾을 수 없어요"
      :description="`'${username}' 님의 정원은 존재하지 않거나 문을 닫았어요.`"
    >
      <template #action>
        <BaseButton :to="{ name: 'home' }">홈으로 가기</BaseButton>
      </template>
    </EmptyState>

    <EmptyState
      v-else-if="error"
      tone="error"
      icon="🥀"
      :heading-level="1"
      title="프로필을 불러오지 못했어요"
      :description="error.message"
    >
      <template #action>
        <BaseButton variant="secondary" @click="execute(username)">다시 시도</BaseButton>
      </template>
    </EmptyState>

    <template v-else-if="headerUser">
      <ProfileHeader
        :user="headerUser"
        :is-me="isMe"
        :follow-pending="isPending(headerUser.username)"
        @toggle-follow="onToggleFollow"
        @open-follows="openFollows"
      />

      <TabNav
        v-model="activeTab"
        class="profile__tabs"
        :tabs="tabs"
        aria-label="프로필 메뉴"
        id-prefix="profile-tabs"
      />

      <div
        v-for="tab in tabs"
        v-show="tab.value === activeTab"
        :id="`profile-tabs-panel-${tab.value}`"
        :key="tab.value"
        class="profile__panel"
        role="tabpanel"
        :aria-labelledby="`profile-tabs-tab-${tab.value}`"
        tabindex="0"
      >
        <template v-if="visited.has(tab.value)">
          <h2 class="sr-only">{{ tab.label }}</h2>
          <ProfileThreadsTab
            v-if="tab.value === 'threads'"
            :key="`threads-${username}`"
            :username="username"
            :is-me="isMe"
          />
          <ProfileShelfTab
            v-else-if="tab.value === 'shelf'"
            :key="`shelf-${username}`"
            :username="username"
            :is-me="isMe"
          />
          <ProfileBadgesTab v-else-if="tab.value === 'badges'" :badges="badges" :is-me="isMe" />
          <ProfileStatsTab
            v-else
            :key="`stats-${username}`"
            :username="username"
            :joined-year="joinedYear"
          />
        </template>
      </div>

      <FollowListModal
        v-model="followModal.open"
        v-model:kind="followModal.kind"
        :username="username"
        :followers-count="headerUser.followers_count ?? null"
        :followings-count="headerUser.followings_count ?? null"
      />
    </template>
  </PageShell>
</template>

<style scoped>
.profile {
  display: flex;
  flex-direction: column;
  gap: var(--sp-8);
}

.profile__tabs {
  margin-bottom: calc(var(--sp-2) * -1);
}

.profile__panel {
  border-radius: var(--radius-md);
}

.profile__panel:focus-visible {
  box-shadow: var(--focus-ring);
}

@media (max-width: 768px) {
  .profile {
    gap: var(--sp-6);
  }
}
</style>
