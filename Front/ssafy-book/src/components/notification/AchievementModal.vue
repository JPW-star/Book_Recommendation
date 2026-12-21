<script setup>
/**
 * AchievementModal — 읽지 않은 LEVEL_UP · BADGE_ACQUIRED 알림이 생기면 축하 모달을 하나씩 띄운다.
 * App.vue 에 로그인 상태일 때만 한 번 둔다(`<AchievementModal v-if="auth.isLoggedIn" />`).
 *
 * - notifications 스토어의 unreadCount 가 처음 잡히거나 늘어날 때 읽지 않은 알림을 확인한다(achievementQueue).
 * - '확인'은 알림을 읽음 처리한다. 닫기(Esc·X)는 읽음 처리 없이 이번 세션에서만 다시 띄우지 않는다.
 * - 랭크 업이면 헤더의 랭크 표시가 바로 바뀌도록 /users/me/ 를 다시 불러온다.
 */
import { computed, shallowRef, watch } from 'vue'
import { useRouter } from 'vue-router'

import { listNotifications } from '@/api/notifications'
import { useAuthStore } from '@/stores/auth'
import { useNotificationStore } from '@/stores/notifications'
import { getNextRank, getRank } from '@/utils/constants'
import { formatNumber } from '@/utils/format'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import { DEFAULT_BADGES, resolveBadge } from '@/components/profile/badges'
import AchievementVisual from './AchievementVisual.vue'
import { createAchievementQueue, fetchAllUnread } from './achievementQueue'
import { getNotificationMessage } from './notificationMeta'

const auth = useAuthStore()
const store = useNotificationStore()
const router = useRouter()

const achievements = createAchievementQueue({
  // 알림 API 에 type 필터가 없어 읽지 않은 알림을 여러 페이지(최대 500개) 훑는다.
  fetchUnread: () => fetchAllUnread((params) => listNotifications(params)),
  markRead: (n) => store.markRead(n.id, { wasUnread: true }),
})

watch(
  () => store.unreadCount,
  (count, previous) => {
    if (count > 0 && (previous === undefined || count > previous)) achievements.check()
  },
  { immediate: true },
)

const current = computed(() => achievements.current.value)
/** 닫히는 동안(transition)에도 마지막 내용을 유지한다. */
const shown = shallowRef(null)
watch(
  current,
  (n) => {
    if (n) shown.value = n
  },
  { immediate: true },
)
const isLevelUp = computed(() => shown.value?.type === 'LEVEL_UP')

watch(
  () => current.value?.id,
  () => {
    if (current.value?.type === 'LEVEL_UP') auth.refreshMe().catch(() => {})
  },
)

const open = computed({
  get: () => Boolean(current.value),
  set: (value) => {
    if (!value) achievements.dismiss()
  },
})

const rank = computed(() => getRank(shown.value?.payload?.rank ?? auth.me?.rank))
const nextRank = computed(() => getNextRank(rank.value.code, auth.me?.reputation ?? 0))
const badge = computed(() => resolveBadge(shown.value?.payload?.badge ?? ''))

const copy = computed(() => {
  if (!shown.value) return null
  if (isLevelUp.value) {
    return {
      eyebrow: '랭크 업',
      title: `'${rank.value.label}' 랭크가 되었어요!`,
      body: nextRank.value
        ? `다음 랭크 '${nextRank.value.label}'까지 ${formatNumber(nextRank.value.remaining)}점 남았어요. 계속 가꿔 볼까요?`
        : '정원이 활짝 피었어요. 가장 높은 랭크에 도달했어요.',
      action: '내 프로필 보기',
      query: undefined,
    }
  }
  return {
    eyebrow: '배지 획득',
    // 기본 표에 없는 배지는 이름을 모르므로 서버 문장을 그대로 쓴다.
    title: DEFAULT_BADGES[badge.value.code]
      ? `'${badge.value.name}' 배지를 얻었어요!`
      : getNotificationMessage(shown.value),
    body: badge.value.description || '정원에 새로운 업적이 심어졌어요.',
    action: '배지 모아 보기',
    query: { tab: 'badges' },
  }
})

function confirm() {
  achievements.acknowledge()
}

function goProfile() {
  const query = copy.value?.query
  achievements.acknowledge()
  if (auth.username) router.push({ name: 'profile', params: { username: auth.username }, query })
}
</script>

<template>
  <BaseModal
    v-model="open"
    size="sm"
    :aria-label="copy ? `${copy.eyebrow}: ${copy.title}` : '축하 알림'"
    initial-focus=".achievement__confirm"
  >
    <div v-if="shown && copy" :key="shown.id" class="achievement">
      <AchievementVisual :rank="isLevelUp ? rank.code : ''" :badge="isLevelUp ? '' : badge.code" />
      <p class="achievement__eyebrow">{{ copy.eyebrow }}</p>
      <h2 class="achievement__title">축하해요!</h2>
      <p class="achievement__headline">{{ copy.title }}</p>
      <p class="achievement__body">{{ copy.body }}</p>
    </div>

    <template #footer>
      <div class="achievement__actions">
        <BaseButton variant="secondary" @click="goProfile">{{ copy?.action }}</BaseButton>
        <BaseButton class="achievement__confirm" @click="confirm">확인</BaseButton>
      </div>
    </template>
  </BaseModal>
</template>

<style scoped>
.achievement {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-2);
  text-align: center;
}

.achievement__eyebrow {
  margin-top: var(--sp-4);
  font-size: var(--fs-12);
  font-weight: 700;
  letter-spacing: 0.08em;
  color: var(--garden-600);
}

.achievement__title {
  font-family: var(--font-serif);
  font-size: var(--fs-32);
  font-weight: 700;
  color: var(--text-strong);
}

.achievement__headline {
  font-size: var(--fs-18);
  font-weight: 700;
  color: var(--garden-700);
  overflow-wrap: anywhere;
}

.achievement__body {
  font-size: var(--fs-14);
  line-height: 1.6;
  color: var(--text-muted);
}

.achievement__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--sp-2);
  width: 100%;
}
</style>
