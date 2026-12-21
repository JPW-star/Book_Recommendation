<script setup>
/**
 * ConfirmDialog — ui 스토어의 confirmState 를 그린다. App.vue 에 한 번만 둔다.
 * 직접 쓰지 말고 useConfirm() 을 호출한다. role=alertdialog, danger 톤이면 취소 버튼에 먼저 포커스.
 */
import { computed } from 'vue'

import { useUiStore } from '@/stores/ui'
import BaseButton from './BaseButton.vue'
import BaseModal from './BaseModal.vue'

const ui = useUiStore()

const state = computed(() => ui.confirmState)
const open = computed({
  get: () => Boolean(ui.confirmState),
  set: (value) => {
    if (!value && ui.confirmState) ui.resolveConfirm(false)
  },
})
</script>

<template>
  <BaseModal
    v-model="open"
    size="sm"
    role="alertdialog"
    :title="state?.title"
    :initial-focus="state?.tone === 'danger' ? '[data-confirm-cancel]' : '[data-confirm-ok]'"
    hide-close
  >
    <p v-if="state?.message" class="confirm__message">{{ state.message }}</p>
    <template #footer>
      <BaseButton variant="secondary" data-confirm-cancel @click="ui.resolveConfirm(false)">
        {{ state?.cancelText ?? '취소' }}
      </BaseButton>
      <BaseButton
        :variant="state?.tone === 'danger' ? 'danger' : 'primary'"
        data-confirm-ok
        @click="ui.resolveConfirm(true)"
      >
        {{ state?.confirmText ?? '확인' }}
      </BaseButton>
    </template>
  </BaseModal>
</template>

<style scoped>
.confirm__message {
  color: var(--text);
  white-space: pre-line;
}
</style>
