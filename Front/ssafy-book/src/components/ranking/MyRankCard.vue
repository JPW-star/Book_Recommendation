<script setup>
/**
 * MyRankCard — 로그인한 사용자의 랭크·점수와 다음 랭크까지의 진행도. 비로그인이면 가입 안내.
 * 값은 auth.me(Me)를 쓴다.
 */
import { computed } from 'vue'

import { useAuthStore } from '@/stores/auth'
import { formatNumber } from '@/utils/format'
import BaseButton from '@/components/common/BaseButton.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import { getRankProgress } from '@/components/profile/rankProgress'

const auth = useAuthStore()

const me = computed(() => auth.me)
const progress = computed(() => getRankProgress(me.value?.rank, me.value?.reputation))
const progressText = computed(() =>
  progress.value.isMax
    ? '최고 랭크에 도달했어요'
    : `다음 랭크 '${progress.value.next.label}'까지 ${formatNumber(progress.value.remaining)}점`,
)
</script>

<template>
  <section class="my-rank card" aria-labelledby="my-rank-title">
    <h2 id="my-rank-title" class="my-rank__title">내 정원</h2>

    <template v-if="me">
      <div class="my-rank__who">
        <UserAvatar :username="me.username" :rank="me.rank" size="lg" show-rank />
        <div>
          <RouterLink
            :to="{ name: 'profile', params: { username: me.username } }"
            class="my-rank__name"
          >
            {{ me.username }}
          </RouterLink>
          <p class="my-rank__rank" :style="{ '--rank-color': progress.current.color }">
            {{ progress.current.icon }} {{ progress.current.label }}
            <span class="my-rank__points">· {{ formatNumber(progress.points) }}점</span>
          </p>
        </div>
      </div>

      <div
        class="my-rank__bar"
        role="progressbar"
        aria-valuemin="0"
        aria-valuemax="100"
        :aria-valuenow="progress.percent"
        :aria-valuetext="progressText"
        aria-label="다음 랭크까지 진행도"
      >
        <span class="my-rank__fill" :style="{ width: `${progress.percent}%` }" />
      </div>
      <p class="my-rank__hint">{{ progressText }}</p>
    </template>

    <template v-else>
      <p class="my-rank__hint">
        로그인하고 기록을 남기면 점수가 쌓여 정원사 랭킹에 이름을 올릴 수 있어요.
      </p>
      <BaseButton :to="{ name: 'signin', query: { redirect: '/ranking' } }" block>
        로그인하고 참여하기
      </BaseButton>
    </template>
  </section>
</template>

<style scoped>
.my-rank {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  padding: var(--sp-6);
  background: linear-gradient(160deg, var(--garden-50) 0%, var(--surface) 70%);
}

.my-rank__title {
  font-family: var(--font-serif);
  font-size: var(--fs-18);
  font-weight: 700;
  color: var(--text-strong);
}

.my-rank__who {
  display: flex;
  align-items: center;
  gap: var(--sp-4);
}

.my-rank__name {
  font-size: var(--fs-18);
  font-weight: 700;
  color: var(--text-strong);
  text-decoration: none;
  overflow-wrap: anywhere;
}

.my-rank__name:hover {
  color: var(--garden-600);
  text-decoration: underline;
}

.my-rank__rank {
  margin-top: var(--sp-1);
  font-size: var(--fs-14);
  font-weight: 700;
  color: var(--rank-color);
}

.my-rank__points {
  font-weight: 500;
  color: var(--text-muted);
}

.my-rank__bar {
  height: 10px;
  background: var(--warm-200);
  border-radius: var(--radius-pill);
  overflow: hidden;
}

.my-rank__fill {
  display: block;
  height: 100%;
  background: linear-gradient(90deg, var(--garden-400), var(--garden-600));
  border-radius: inherit;
  transition: width var(--dur) var(--ease);
}

.my-rank__hint {
  font-size: var(--fs-14);
  line-height: 1.6;
  color: var(--text-muted);
}
</style>
