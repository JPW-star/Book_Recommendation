<script setup>
/**
 * 신고 관리 (/admin/reports, staff 전용) — 상태 탭(대기/처리됨/기각, ?status= 동기화), 페이지 번호 이동.
 * 대기 목록에서 숨기기·기각하면 바로 목록에서 뺀다(낙관적). 숨기기는 같은 대상의 대기 신고를 모두 처리하므로
 * 같은 대상의 항목을 함께 뺀다. 실패하면 서버 목록으로 다시 맞춘다.
 */
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { listReports, resolveReport, unhideContent } from '@/api/moderation'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import PageHeader from '@/components/common/PageHeader.vue'
import Pagination from '@/components/common/Pagination.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import TabNav from '@/components/common/TabNav.vue'
import PageShell from '@/components/layout/PageShell.vue'
import ReportItem from '@/components/moderation/ReportItem.vue'
import { useConfirm } from '@/composables/useConfirm'
import { usePaginatedList } from '@/composables/usePaginatedList'
import { useToast } from '@/composables/useToast'
import { REPORT_STATUS } from '@/utils/constants'
import { josa } from '@/utils/josa'

const TABS = Object.values(REPORT_STATUS).map(({ value, label }) => ({ value, label }))
const ID_PREFIX = 'reports'
const PAGE_SIZE = 20

const route = useRoute()
const router = useRouter()
const toast = useToast()
const confirm = useConfirm()

const status = computed({
  get: () => (REPORT_STATUS[route.query.status] ? route.query.status : 'PENDING'),
  set: (value) =>
    router.replace({ query: { ...route.query, status: value === 'PENDING' ? undefined : value } }),
})

const list = usePaginatedList(listReports, {
  params: () => ({ status: status.value }),
  mode: 'replace',
  pageSize: PAGE_SIZE,
})
/** Pagination 표시용 — 탭 변경·재조회로 바뀐 실제 페이지를 따라간다. */
const page = ref(1)
watch(list.page, (value) => value > 0 && (page.value = value))

const busy = ref(new Set())
function setBusy(id, on) {
  const next = new Set(busy.value)
  if (on) next.add(id)
  else next.delete(id)
  busy.value = next
}

const targetKey = (report) => `${report.target_type}:${report.target?.id}`
const noun = (report) => (report.target_type === 'comment' ? '댓글' : '스레드')

/** 현재 페이지가 비면 남은 페이지 범위 안에서 다시 불러온다. */
function refillIfEmpty() {
  if (list.items.value.length === 0 && list.count.value > 0) list.goTo(list.page.value)
}

async function resolve(report, action) {
  const hide = action === 'hide'
  const ok = await confirm(
    hide
      ? {
          title: `${noun(report)} 숨기기`,
          message: `이 ${josa(noun(report), '을/를')} 숨기고 같은 대상에 대한 대기 신고를 모두 처리해요. 작성자에게 숨김 알림이 가요.`,
          confirmText: '숨기기',
          tone: 'danger',
        }
      : {
          title: '신고 기각',
          message: '이 신고를 기각할까요? 대상 글은 그대로 남아요.',
          confirmText: '기각',
        },
  )
  if (!ok) return

  setBusy(report.id, true)
  const key = targetKey(report)
  if (status.value === 'PENDING') {
    list.removeItem((r) => (hide ? targetKey(r) === key : r.id === report.id))
  }
  try {
    await resolveReport(report.id, action)
    toast.success(hide ? `${josa(noun(report), '을/를')} 숨겼어요.` : '신고를 기각했어요.')
    refillIfEmpty()
  } catch (error) {
    toast.error(error)
    list.reload({ keepPage: true })
  } finally {
    setBusy(report.id, false)
  }
}

async function unhide(report) {
  const ok = await confirm({
    title: '숨김 해제',
    message: `숨김을 해제하면 이 ${josa(noun(report), '이/가')} 다시 모든 사용자에게 보여요.`,
    confirmText: '숨김 해제',
  })
  if (!ok) return
  setBusy(report.id, true)
  try {
    await unhideContent(report.target_type, report.target.id)
    const key = targetKey(report)
    list.updateItem(
      (r) => targetKey(r) === key,
      (r) => ({ ...r, target: { ...r.target, is_hidden: false } }),
    )
    toast.success('숨김을 해제했어요.')
  } catch (error) {
    toast.error(error)
  } finally {
    setBusy(report.id, false)
  }
}

const emptyCopy = computed(
  () =>
    ({
      PENDING: { icon: '🌿', title: '처리할 신고가 없어요', description: '정원이 평화로워요.' },
      RESOLVED: { icon: '🗂️', title: '처리된 신고가 없어요', description: '' },
      DISMISSED: { icon: '🗂️', title: '기각된 신고가 없어요', description: '' },
    })[status.value],
)
</script>

<template>
  <PageShell>
    <PageHeader
      eyebrow="관리자"
      title="신고 관리"
      description="신고된 스레드와 댓글을 검토하고 숨기거나 기각해요."
    >
      <TabNav
        v-model="status"
        class="reports__tabs"
        :tabs="TABS"
        aria-label="신고 상태"
        :id-prefix="ID_PREFIX"
      />
    </PageHeader>

    <div
      :id="`${ID_PREFIX}-panel-${status}`"
      class="reports__panel"
      role="tabpanel"
      :aria-labelledby="`${ID_PREFIX}-tab-${status}`"
      :aria-busy="list.loading.value ? 'true' : 'false'"
    >
      <div v-if="list.loading.value && !list.loaded.value" class="reports__list">
        <span class="sr-only" role="status">신고 목록을 불러오는 중</span>
        <Skeleton v-for="n in 3" :key="n" height="180px" radius="lg" />
      </div>

      <EmptyState
        v-else-if="list.error.value"
        tone="error"
        icon="🥀"
        title="신고 목록을 불러오지 못했어요"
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
      />

      <template v-else>
        <p class="reports__count" aria-live="polite">
          {{ TABS.find((t) => t.value === status)?.label }} 신고 {{ list.count.value }}건
        </p>
        <ul class="reports__list" role="list">
          <li v-for="report in list.items.value" :key="report.id">
            <ReportItem
              :report="report"
              :busy="busy.has(report.id)"
              @hide="resolve($event, 'hide')"
              @dismiss="resolve($event, 'dismiss')"
              @unhide="unhide"
            />
          </li>
        </ul>
        <Pagination
          v-if="list.totalPages.value > 1"
          v-model="page"
          class="reports__pagination"
          :total-pages="list.totalPages.value"
          aria-label="신고 목록 페이지"
          @change="list.goTo"
        />
      </template>
    </div>
  </PageShell>
</template>

<style scoped>
.reports__tabs {
  margin-top: var(--sp-6);
}

.reports__panel {
  margin-top: var(--sp-6);
}

.reports__count {
  margin-bottom: var(--sp-3);
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.reports__list {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  padding: 0;
  list-style: none;
}

.reports__pagination {
  margin-top: var(--sp-8);
}
</style>
