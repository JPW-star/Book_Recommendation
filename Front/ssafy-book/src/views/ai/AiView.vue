<script setup>
/**
 * AI 추천 (/ai, 로그인 필요) — 탭: 추천 받기 / 추천 기록 (?tab=history 와 동기화).
 * 추천 받기: 조건 폼 → (최대 수십 초) 단계별 진행 안내·취소 → 결과 3권 + 피드백. 아래에 "취향 저격 추천"(for-you).
 */
import { computed, nextTick, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { getFieldErrors } from '@/api/http'
import AiForYouStrip from '@/components/ai/AiForYouStrip.vue'
import AiHistoryList from '@/components/ai/AiHistoryList.vue'
import AiIntro from '@/components/ai/AiIntro.vue'
import AiProgress from '@/components/ai/AiProgress.vue'
import AiRecommendForm from '@/components/ai/AiRecommendForm.vue'
import AiResultList from '@/components/ai/AiResultList.vue'
import { describeRecommendationError, useRecommendation } from '@/components/ai/useRecommendation'
import { useRecommendationOptions } from '@/components/ai/useRecommendationOptions'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import TabNav from '@/components/common/TabNav.vue'
import PageShell from '@/components/layout/PageShell.vue'
import { useToast } from '@/composables/useToast'

const TABS = [
  { value: 'recommend', label: '추천 받기' },
  { value: 'history', label: '추천 기록' },
]
const ID_PREFIX = 'ai'

const route = useRoute()
const router = useRouter()
const toast = useToast()

const tab = computed({
  get: () => (route.query.tab === 'history' ? 'history' : 'recommend'),
  set: (value) =>
    router.replace({ query: { ...route.query, tab: value === 'history' ? 'history' : undefined } }),
})

const options = useRecommendationOptions()
const rec = useRecommendation()
const resultList = ref(null)

const errorMessage = computed(() => describeRecommendationError(rec.error.value))
const serverErrors = computed(() =>
  rec.error.value?.status === 400 ? getFieldErrors(rec.error.value) : {},
)

/** 요청이 끝나면 결과 제목으로 포커스를 옮기고(스크린리더 안내), 취소면 알려 준다. */
async function settle(request) {
  const data = await request
  if (data) {
    await nextTick()
    resultList.value?.focus()
  } else if (rec.canceled.value) {
    toast.info('추천 요청을 취소했어요.')
  }
}

const onSubmit = (form) => settle(rec.submit(form))
const onRetry = () => settle(rec.retry())
</script>

<template>
  <PageShell>
    <PageHeader
      eyebrow="AI 큐레이터"
      title="오늘의 책을 골라 드릴게요"
      description="장르와 기분, 읽고 싶은 깊이를 고르면 AI가 서가에서 세 권을 추천해요."
    >
      <TabNav
        v-model="tab"
        class="ai__tabs"
        :tabs="TABS"
        aria-label="AI 추천 메뉴"
        :id-prefix="ID_PREFIX"
      />
    </PageHeader>

    <div
      v-if="tab === 'recommend'"
      :id="`${ID_PREFIX}-panel-recommend`"
      class="ai__panel"
      role="tabpanel"
      :aria-labelledby="`${ID_PREFIX}-tab-recommend`"
    >
      <div class="ai__layout">
        <section class="ai__card ai__form-card" aria-labelledby="ai-form-title">
          <h2 id="ai-form-title" class="ai__card-title">추천 조건</h2>
          <div v-if="options.loading.value && !options.data.value" aria-busy="true">
            <span class="sr-only" role="status">추천 옵션을 불러오는 중</span>
            <Skeleton v-for="n in 3" :key="n" class="ai__form-skeleton" height="72px" />
          </div>
          <EmptyState
            v-else-if="options.error.value"
            tone="error"
            compact
            icon="🥀"
            :heading-level="3"
            title="추천 옵션을 불러오지 못했어요"
            :description="options.error.value.message"
          >
            <template #action>
              <BaseButton variant="secondary" size="sm" @click="options.execute()">
                다시 시도
              </BaseButton>
            </template>
          </EmptyState>
          <template v-else-if="options.data.value">
            <p v-if="options.data.value.fallback" class="ai__fallback-note">
              추천 옵션을 불러오지 못해 기본 선택지를 보여 드려요.
            </p>
            <AiRecommendForm
              :options="options.data.value"
              :loading="rec.loading.value"
              :server-errors="serverErrors"
              @submit="onSubmit"
            />
          </template>
        </section>

        <div class="ai__card ai__result-card">
          <AiProgress v-if="rec.loading.value" @cancel="rec.cancel" />
          <div v-else-if="rec.error.value" class="ai__error" role="alert">
            <p class="ai__error-title">추천을 받지 못했어요</p>
            <p class="ai__error-message">{{ errorMessage }}</p>
            <BaseButton
              v-if="rec.error.value.status !== 429"
              variant="secondary"
              size="sm"
              @click="onRetry"
            >
              다시 시도
            </BaseButton>
          </div>
          <AiResultList v-else-if="rec.result.value" ref="resultList" :result="rec.result.value" />
          <AiIntro v-else />
        </div>
      </div>

      <AiForYouStrip class="ai__for-you" />
    </div>

    <div
      v-else
      :id="`${ID_PREFIX}-panel-history`"
      class="ai__panel"
      role="tabpanel"
      :aria-labelledby="`${ID_PREFIX}-tab-history`"
    >
      <AiHistoryList :options="options.data.value" @start="tab = 'recommend'" />
    </div>
  </PageShell>
</template>

<style scoped>
.ai__tabs {
  margin-top: var(--sp-6);
}

.ai__panel {
  margin-top: var(--sp-6);
}

.ai__layout {
  display: grid;
  grid-template-columns: minmax(0, 5fr) minmax(0, 6fr);
  gap: var(--sp-6);
  align-items: start;
}

.ai__card {
  padding: var(--sp-6);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xs);
}

.ai__form-card {
  display: flex;
  flex-direction: column;
  gap: var(--sp-5);
}

.ai__card-title {
  font-size: var(--fs-20);
}

.ai__form-skeleton + .ai__form-skeleton {
  margin-top: var(--sp-4);
}

.ai__fallback-note {
  padding: var(--sp-2) var(--sp-3);
  font-size: var(--fs-14);
  color: var(--warning-text);
  background: var(--gold-soft);
  border-radius: var(--radius-sm);
}

.ai__result-card {
  min-height: 420px;
  background: linear-gradient(160deg, var(--garden-50), var(--warm-50) 60%);
}

.ai__error {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-3);
  padding: var(--sp-10) var(--sp-4);
  text-align: center;
}

.ai__error-title {
  font-size: var(--fs-20);
  font-weight: 700;
  color: var(--text-strong);
}

.ai__error-message {
  max-width: 420px;
  color: var(--danger-strong);
}

.ai__for-you {
  margin-top: var(--sp-12);
}

@media (max-width: 1024px) {
  .ai__layout {
    grid-template-columns: 1fr;
  }

  .ai__result-card {
    min-height: 0;
  }
}

@media (max-width: 480px) {
  .ai__card {
    padding: var(--sp-4);
    border-radius: var(--radius-lg);
  }
}
</style>
