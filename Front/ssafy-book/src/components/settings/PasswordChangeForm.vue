<script setup>
/**
 * PasswordChangeForm — 비밀번호 변경 (POST /auth/password/change/ → 204).
 * 비밀번호가 없는 구글 전용 계정에서는 화면이 이 폼 대신 안내 문구를 보여 준다.
 */
import { reactive, ref } from 'vue'

import { changePassword } from '@/api/auth'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import BaseButton from '@/components/common/BaseButton.vue'
import FormField from '@/components/common/FormField.vue'
import FormAlert from '@/components/auth/FormAlert.vue'
import { PASSWORD_MIN } from '@/components/auth/formErrors'
import { useFormErrors } from '@/components/auth/useFormErrors'

const auth = useAuthStore()
const toast = useToast()

const FIELDS = ['old_password', 'new_password1', 'new_password2']
const empty = () => Object.fromEntries(FIELDS.map((f) => [f, '']))

const formEl = ref(null)
const form = reactive(empty())
const saving = ref(false)
const { errors, formError, clear, setLocal, fromError, focusFirstInvalid } = useFormErrors(FIELDS)

function validate() {
  const local = {}
  if (!form.old_password) local.old_password = '지금 쓰는 비밀번호를 입력해 주세요.'
  if (!form.new_password1) local.new_password1 = '새 비밀번호를 입력해 주세요.'
  else if (form.new_password1.length < PASSWORD_MIN)
    local.new_password1 = `비밀번호는 ${PASSWORD_MIN}자 이상이어야 해요.`
  else if (form.new_password1 === form.old_password)
    local.new_password1 = '지금 쓰는 비밀번호와 다른 비밀번호를 입력해 주세요.'
  if (!form.new_password2) local.new_password2 = '새 비밀번호를 한 번 더 입력해 주세요.'
  else if (form.new_password1 && form.new_password1 !== form.new_password2)
    local.new_password2 = '새 비밀번호가 서로 달라요.'
  return local
}

async function submit() {
  if (saving.value) return
  if (setLocal(validate())) return focusFirstInvalid(formEl)

  saving.value = true
  try {
    await changePassword({ ...form })
    Object.assign(form, empty())
    toast.success('비밀번호를 바꿨어요.')
  } catch (err) {
    fromError(err)
    focusFirstInvalid(formEl)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <form ref="formEl" class="settings-form" novalidate @submit.prevent="submit">
    <!-- 비밀번호 관리자가 어느 계정의 비밀번호인지 알 수 있도록 -->
    <input
      class="sr-only"
      type="text"
      name="username"
      autocomplete="username"
      :value="auth.me?.username ?? ''"
      readonly
      tabindex="-1"
      aria-hidden="true"
    />
    <FormAlert :message="formError" />

    <FormField
      v-model="form.old_password"
      label="현재 비밀번호"
      type="password"
      name="old_password"
      autocomplete="current-password"
      :error="errors.old_password"
      required
      @update:model-value="clear('old_password')"
    />
    <FormField
      v-model="form.new_password1"
      label="새 비밀번호"
      type="password"
      name="new_password1"
      autocomplete="new-password"
      :hint="`${PASSWORD_MIN}자 이상, 너무 흔하거나 아이디와 비슷한 비밀번호는 쓸 수 없어요.`"
      :error="errors.new_password1"
      required
      @update:model-value="clear('new_password1')"
    />
    <FormField
      v-model="form.new_password2"
      label="새 비밀번호 확인"
      type="password"
      name="new_password2"
      autocomplete="new-password"
      :error="errors.new_password2"
      required
      @update:model-value="clear('new_password2')"
    />

    <div class="settings-form__actions">
      <BaseButton type="submit" :loading="saving">비밀번호 바꾸기</BaseButton>
    </div>
  </form>
</template>

<style scoped>
.settings-form {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.settings-form__actions {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 480px) {
  .settings-form__actions > * {
    flex: 1;
  }
}
</style>
