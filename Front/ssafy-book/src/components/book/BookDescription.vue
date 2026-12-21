<script setup>
/**
 * BookDescription — '책 소개' 섹션. 5줄로 접어 두고, 실제로 잘릴 때만 '더 보기'(aria-expanded) 버튼을 보여 준다.
 *
 * 글자 수가 아니라 렌더링 결과(scrollHeight > clientHeight)로 잘림을 판단한다. 짧은 줄이 많거나 화면이 넓어
 * 5줄 안에 다 들어가면 버튼이 없다. 화면 폭이 바뀌면(ResizeObserver) 다시 잰다.
 *
 * Props
 * - text: 소개 본문(줄바꿈 유지, HTML 아님)
 */
import { computed, nextTick, onBeforeUnmount, onMounted, ref, useId, watch } from 'vue'

const props = defineProps({
  text: { type: String, default: '' },
})

const uid = useId()
const headingId = `desc-${uid}-title`
const bodyId = `desc-${uid}-body`

const content = computed(() => (props.text ?? '').trim())
const body = ref(null)
const expanded = ref(false)
/** 접힌 상태에서 내용이 잘리는지(측정값). 펼친 동안에는 마지막 측정값을 유지한다. */
const clamped = ref(false)
const collapsible = computed(() => clamped.value || expanded.value)

/** 접힌 상태(line-clamp)에서만 잰다. 펼쳐 둔 동안에는 버튼(접기)을 그대로 둔다. */
function measure() {
  const el = body.value
  if (!el || expanded.value) return
  // 소수점 반올림 오차로 1px 차이가 나는 경우는 잘린 것으로 보지 않는다.
  clamped.value = el.scrollHeight - el.clientHeight > 1
}

let observer = null

function observe(el) {
  observer?.disconnect()
  observer = null
  if (!el || typeof ResizeObserver === 'undefined') return
  observer = new ResizeObserver(() => measure())
  observer.observe(el)
}

watch(
  body,
  (el) => {
    observe(el)
    measure()
  },
  { flush: 'post' },
)

watch(
  () => props.text,
  async () => {
    expanded.value = false
    clamped.value = false
    await nextTick()
    measure()
  },
)

onMounted(() => {
  observe(body.value)
  measure()
})
onBeforeUnmount(() => {
  observer?.disconnect()
  observer = null
})

async function toggle() {
  expanded.value = !expanded.value
  if (!expanded.value) {
    await nextTick()
    measure()
  }
}
</script>

<template>
  <section class="description" :aria-labelledby="headingId">
    <h2 :id="headingId" class="description__title">책 소개</h2>
    <p
      v-if="content"
      :id="bodyId"
      ref="body"
      class="description__body"
      :class="{ 'is-collapsed': !expanded }"
    >
      {{ content }}
    </p>
    <p v-else class="description__empty">등록된 소개가 없어요.</p>
    <button
      v-if="collapsible"
      type="button"
      class="description__toggle"
      :aria-expanded="String(expanded)"
      :aria-controls="bodyId"
      @click="toggle"
    >
      {{ expanded ? '접기' : '더 보기' }}
    </button>
  </section>
</template>

<style scoped>
.description {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--sp-3);
}

.description__title {
  font-size: var(--fs-20);
  color: var(--text-strong);
}

.description__body {
  color: var(--text);
  line-height: 1.8;
  white-space: pre-line;
  word-break: keep-all;
  overflow-wrap: anywhere;
}

.description__body.is-collapsed {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 5;
  line-clamp: 5;
  overflow: hidden;
}

.description__empty {
  color: var(--text-muted);
}

.description__toggle {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-700);
  text-decoration: underline;
  text-underline-offset: 3px;
}

.description__toggle:hover {
  color: var(--garden-900);
}
</style>
