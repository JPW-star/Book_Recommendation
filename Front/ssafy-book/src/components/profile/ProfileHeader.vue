<script setup>
/**
 * ProfileHeader — 프로필 상단 카드: 아바타(랭크 테두리), 이름(h1), 랭크·평판 진행도, 소개, 활동 수,
 * 팔로워/팔로잉(누르면 목록 모달), 팔로우 버튼(남의 프로필) 또는 설정 버튼(내 프로필).
 *
 * Props: user(UserPublic, 필수), isMe, followPending
 * Emits: toggle-follow, open-follows('followers' | 'followings')
 */
import { computed } from 'vue'

import { getRank } from '@/utils/constants'
import { formatDate, formatNumber } from '@/utils/format'
import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import Chip from '@/components/common/Chip.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import FollowButton from './FollowButton.vue'
import RankProgress from './RankProgress.vue'

const props = defineProps({
  user: { type: Object, required: true },
  isMe: { type: Boolean, default: false },
  followPending: { type: Boolean, default: false },
})

const emit = defineEmits(['toggle-follow', 'open-follows'])

const rank = computed(() => getRank(props.user.rank))
const joined = computed(() => formatDate(props.user.date_joined))

const stats = computed(() => [
  { key: 'threads', label: '기록', value: props.user.threads_count },
  { key: 'read', label: '다 읽은 책', value: props.user.read_count },
  { key: 'followers', label: '팔로워', value: props.user.followers_count, opens: 'followers' },
  { key: 'followings', label: '팔로잉', value: props.user.followings_count, opens: 'followings' },
])
</script>

<template>
  <section class="profile-header" aria-labelledby="profile-name">
    <div class="profile-header__main">
      <UserAvatar :username="user.username" :rank="user.rank" size="xl" show-rank />

      <div class="profile-header__info">
        <div class="profile-header__title-row">
          <h1 id="profile-name" class="profile-header__name">{{ user.username }}</h1>
          <Chip size="sm" :color="rank.color">{{ rank.icon }} {{ rank.label }}</Chip>
        </div>
        <p v-if="user.bio" class="profile-header__bio">{{ user.bio }}</p>
        <p v-else class="profile-header__bio is-empty">
          {{ isMe ? '아직 소개가 없어요. 설정에서 나를 소개해 보세요.' : '아직 소개가 없어요.' }}
        </p>
        <p v-if="joined" class="profile-header__joined">
          <AppIcon name="calendar" :size="14" /> {{ joined }}부터 정원을 가꾸는 중
        </p>
      </div>

      <div class="profile-header__actions">
        <BaseButton v-if="isMe" variant="secondary" :to="{ name: 'settings' }">
          <template #icon><AppIcon name="settings" :size="16" /></template>
          설정
        </BaseButton>
        <FollowButton
          v-else
          :username="user.username"
          :following="Boolean(user.is_following)"
          :pending="followPending"
          @toggle="emit('toggle-follow')"
        />
      </div>
    </div>

    <RankProgress
      class="profile-header__progress"
      :rank="user.rank"
      :reputation="user.reputation ?? 0"
    />

    <ul class="profile-header__stats list-reset">
      <li v-for="stat in stats" :key="stat.key">
        <button
          v-if="stat.opens"
          type="button"
          class="profile-header__stat is-button"
          aria-haspopup="dialog"
          @click="emit('open-follows', stat.opens)"
        >
          <span class="profile-header__stat-value">{{ formatNumber(stat.value) }}</span>
          <span class="profile-header__stat-label">{{ stat.label }}</span>
        </button>
        <div v-else class="profile-header__stat">
          <span class="profile-header__stat-value">{{ formatNumber(stat.value) }}</span>
          <span class="profile-header__stat-label">{{ stat.label }}</span>
        </div>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.profile-header {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
  padding: var(--sp-8);
  background: linear-gradient(135deg, var(--warm-50) 0%, var(--garden-50) 100%);
  border: 1px solid var(--garden-100);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-sm);
}

.profile-header__main {
  display: flex;
  align-items: flex-start;
  gap: var(--sp-6);
}

.profile-header__info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
}

.profile-header__title-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--sp-3);
}

.profile-header__name {
  margin: 0;
  font-family: var(--font-serif);
  font-size: var(--fs-32);
  color: var(--text-strong);
  overflow-wrap: anywhere;
}

.profile-header__bio {
  margin: 0;
  color: var(--text);
  white-space: pre-line;
}

.profile-header__bio.is-empty,
.profile-header__joined {
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.profile-header__joined {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-1);
  margin: 0;
}

.profile-header__progress {
  max-width: 560px;
}

.profile-header__stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--sp-3);
  margin: 0;
}

.profile-header__stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  width: 100%;
  padding: var(--sp-3) var(--sp-2);
  background: var(--surface);
  border: 1px solid var(--warm-200);
  border-radius: var(--radius-md);
}

.profile-header__stat.is-button {
  cursor: pointer;
  transition:
    border-color var(--dur-fast) var(--ease),
    background-color var(--dur-fast) var(--ease);
}

.profile-header__stat.is-button:hover {
  background: var(--garden-50);
  border-color: var(--garden-200);
}

.profile-header__stat-value {
  font-size: var(--fs-20);
  font-weight: 700;
  color: var(--text-strong);
}

.profile-header__stat-label {
  font-size: var(--fs-12);
  color: var(--text-muted);
}

@media (max-width: 768px) {
  .profile-header {
    padding: var(--sp-6) var(--sp-4);
  }

  .profile-header__main {
    flex-wrap: wrap;
    gap: var(--sp-4);
  }

  .profile-header__info {
    flex-basis: calc(100% - 120px);
  }

  .profile-header__actions {
    width: 100%;
  }

  .profile-header__actions > * {
    width: 100%;
  }

  .profile-header__name {
    font-size: var(--fs-24);
  }
}

@media (max-width: 480px) {
  .profile-header__stats {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
