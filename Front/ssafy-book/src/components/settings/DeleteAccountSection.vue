<script setup>
/**
 * DeleteAccountSection — 회원 탈퇴 (DELETE /users/me/ → 204).
 * 비밀번호 계정은 {password}, 구글 전용 계정은 "탈퇴"를 그대로 입력해 {confirm: '탈퇴'} 를 보낸다.
 * useConfirm(danger) 로 한 번 더 확인한 뒤 요청하고, 성공하면 'deleted' 를 내보낸다
 * (로그아웃·이동은 화면이 한다).
 *
 * Emits: deleted
 */
import { computed, ref } from 'vue'

import { deleteMe } from '@/api/users'
import { useConfirm } from '@/composables/useConfirm'
import { useAuthStore } from '@/stores/auth'
import BaseButton from '@/components/common/BaseButton.vue'
import FormField from '@/components/common/FormField.vue'
import FormAlert from '@/components/auth/FormAlert.vue'
import { useFormErrors } from '@/components/auth/useFormErrors'

const emit = defineEmits(['deleted'])

const CONFIRM_WORD = '탈퇴'

const auth = useAuthStore()
const confirm = useConfirm()

const formEl = ref(null)
const value = ref('')
const deleting = ref(false)
const { errors, formError, clear, setLocal, fromError, focusFirstInvalid } = useFormErrors([
  'password',
  'confirm',
])

const hasPassword = computed(() => auth.me?.has_password !== false)
const field = computed(() => (hasPassword.value ? 'password' : 'confirm'))
const ready = computed(() =>
  hasPassword.value ? value.value.length > 0 : value.value.trim() === CONFIRM_WORD,
)

async function submit() {
  if (deleting.value) return
  if (!ready.value) {
    setLocal({
      [field.value]: hasPassword.value
        ? '비밀번호를 입력해 주세요.'
        : `확인을 위해 '${CONFIRM_WORD}'를 정확히 입력해 주세요.`,
    })
    return focusFirstInvalid(formEl)
  }

  const ok = await confirm({
    title: '정말 탈퇴할까요?',
    message: '탈퇴하면 계정과 서재, 배지, 알림이 모두 사라지고 되돌릴 수 없어요.',
    confirmText: '탈퇴하기',
    cancelText: '더 머물기',
    tone: 'danger',
  })
  if (!ok) return

  deleting.value = true
  try {
    await deleteMe(hasPassword.value ? { password: value.value } : { confirm: CONFIRM_WORD })
    emit('deleted')
  } catch (err) {
    fromError(err)
    focusFirstInvalid(formEl)
  } finally {
    deleting.value = false
  }
}
</script>

<template>
  <form ref="formEl" class="danger-form" novalidate @submit.prevent="submit">
    <ul class="danger-form__list">
      <li>작성한 기록과 댓글, 서재와 별점, 배지가 함께 사라져요.</li>
      <li>같은 아이디로 다시 가입할 수 있지만 기록은 복구되지 않아요.</li>
    </ul>

    <FormAlert :message="formError" />

    <FormField
      v-if="hasPassword"
      v-model="value"
      label="비밀번호 확인"
      type="password"
      name="password"
      autocomplete="current-password"
      :error="errors.password"
      required
      @update:model-value="clear('password')"
    />
    <FormField
      v-else
      v-model="value"
      :label="`확인을 위해 '${CONFIRM_WORD}'를 입력하세요`"
      name="confirm"
      autocomplete="off"
      :placeholder="CONFIRM_WORD"
      hint="구글 계정으로 가입해 비밀번호 대신 확인 문구를 입력해요."
      :error="errors.confirm"
      required
      @update:model-value="clear('confirm')"
    />

    <div class="danger-form__actions">
      <BaseButton type="submit" variant="danger" :loading="deleting" :disabled="!ready">
        회원 탈퇴
      </BaseButton>
    </div>
  </form>
</template>

<style scoped>
.danger-form {
  display: flex;
  flex-direction: column;
  gap: var(--sp-5);
}

.danger-form__list {
  margin: 0;
  padding: var(--sp-4) var(--sp-4) var(--sp-4) var(--sp-8);
  font-size: var(--fs-14);
  line-height: 1.7;
  color: var(--danger-strong);
  background: var(--danger-soft);
  border-radius: var(--radius-md);
}

.danger-form__actions {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 480px) {
  .danger-form__actions > * {
    flex: 1;
  }
}
</style>
