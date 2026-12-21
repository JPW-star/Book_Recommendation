<script setup>
/**
 * FollowListModal — 팔로워/팔로잉 목록 대화상자. 탭으로 전환하고, '더 보기'로 이어 불러온다.
 * 각 행: 아바타 + 이름(프로필 링크, 누르면 닫힘) + 팔로우 버튼(나 자신 제외, 낙관적 토글).
 *
 * v-model: 열림 여부 / v-model:kind: 'followers' | 'followings'
 * Props: username(필수), followersCount, followingsCount
 */
import { computed, reactive, watch } from 'vue'
import { RouterLink } from 'vue-router'

import { getFollowers, getFollowings } from '@/api/users'
import { usePaginatedList } from '@/composables/usePaginatedList'
import { useAuthStore } from '@/stores/auth'
import { getRank } from '@/utils/constants'
import BaseModal from '@/components/common/BaseModal.vue'
import TabNav from '@/components/common/TabNav.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import AsyncListState from './AsyncListState.vue'
import FollowButton from './FollowButton.vue'
import { useFollowToggle } from './useFollowToggle'

const open = defineModel({ type: Boolean, default: false })
const kind = defineModel('kind', { type: String, default: 'followers' })

const props = defineProps({
  username: { type: String, required: true },
  followersCount: { type: Number, default: null },
  followingsCount: { type: Number, default: null },
})

const auth = useAuthStore()
const { toggle, isPending } = useFollowToggle()

const tabs = computed(() => [
  { value: 'followers', label: '팔로워', count: props.followersCount },
  { value: 'followings', label: '팔로잉', count: props.followingsCount },
])

const list = reactive(
  usePaginatedList(
    (params, config) =>
      (kind.value === 'followings' ? getFollowings : getFollowers)(props.username, params, config),
    { immediate: false },
  ),
)

watch(
  () => [open.value, kind.value, props.username],
  ([isOpen]) => {
    if (isOpen) list.reload()
  },
  { immediate: true },
)

const emptyTitle = computed(() =>
  kind.value === 'followings' ? '아직 팔로우한 사람이 없어요' : '아직 팔로워가 없어요',
)

function onToggle(item) {
  toggle({
    username: item.username,
    following: Boolean(item.is_following),
    apply: ({ following }) =>
      list.updateItem(
        (u) => u.username === item.username,
        (u) => ({ ...u, is_following: following }),
      ),
  })
}
</script>

<template>
  <BaseModal v-model="open" :title="`${username}님의 정원 친구들`" size="sm">
    <TabNav
      v-model="kind"
      :tabs="tabs"
      aria-label="팔로워·팔로잉"
      id-prefix="follow-tabs"
      variant="pill"
    />
    <div
      :id="`follow-tabs-panel-${kind}`"
      class="follow-list"
      role="tabpanel"
      :aria-labelledby="`follow-tabs-tab-${kind}`"
    >
      <AsyncListState
        :list="list"
        :skeleton-count="4"
        skeleton-height="48px"
        empty-icon="🌿"
        :empty-title="emptyTitle"
        manual
        compact
      >
        <template #default="{ items }">
          <ul class="follow-list__items list-reset">
            <li v-for="item in items" :key="item.id ?? item.username" class="follow-list__row">
              <UserAvatar :username="item.username" :rank="item.rank" size="md" show-rank />
              <div class="follow-list__who">
                <RouterLink
                  class="follow-list__name"
                  :to="{ name: 'profile', params: { username: item.username } }"
                  @click="open = false"
                >
                  {{ item.username }}
                </RouterLink>
                <span class="follow-list__rank" :style="{ color: getRank(item.rank).color }">
                  {{ getRank(item.rank).icon }} {{ getRank(item.rank).label }}
                </span>
              </div>
              <FollowButton
                v-if="item.username !== auth.username"
                size="sm"
                :username="item.username"
                :following="Boolean(item.is_following)"
                :pending="isPending(item.username)"
                @toggle="onToggle(item)"
              />
            </li>
          </ul>
        </template>
      </AsyncListState>
    </div>
  </BaseModal>
</template>

<style scoped>
.follow-list {
  margin-top: var(--sp-4);
  min-height: 200px;
}

.follow-list__items {
  display: flex;
  flex-direction: column;
  margin: 0;
}

.follow-list__row {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  padding: var(--sp-3) 0;
  border-bottom: 1px solid var(--warm-200);
}

.follow-list__row:last-child {
  border-bottom: 0;
}

.follow-list__who {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.follow-list__name {
  font-weight: 700;
  color: var(--text-strong);
  text-decoration: none;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.follow-list__name:hover {
  text-decoration: underline;
}

.follow-list__rank {
  font-size: var(--fs-12);
  font-weight: 600;
}
</style>
