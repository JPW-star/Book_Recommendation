<script setup>
/**
 * ProfileSettingsForm — 이메일·소개·관심 장르 수정 (PATCH /users/me/ → auth.setMe).
 * 아이디는 바꿀 수 없어 읽기 전용으로 보여 준다. 바뀐 내용이 없으면 저장 버튼을 끈다.
 *
 * v-model:dirty — 저장하지 않은 변경이 있는지(화면의 이탈 확인용)
 */
import { computed, reactive, ref, watch } from 'vue'

import { updateMe } from '@/api/users'
import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import { LIMITS } from '@/utils/constants'
import BaseButton from '@/components/common/BaseButton.vue'
import FormField from '@/components/common/FormField.vue'
import FormAlert from '@/components/auth/FormAlert.vue'
import { isValidEmail } from '@/components/auth/formErrors'
import { useFormErrors } from '@/components/auth/useFormErrors'
import CategoryPicker from './CategoryPicker.vue'
import {
  PROFILE_FIELD_MAP,
  buildProfilePayload,
  cloneSnapshot,
  isProfileDirty,
  snapshotMe,
} from './profileForm'

const dirty = defineModel('dirty', { type: Boolean, default: false })

const auth = useAuthStore()
const toast = useToast()

const formEl = ref(null)
const initial = ref(snapshotMe(auth.me))
const form = reactive(cloneSnapshot(initial.value))
const saving = ref(false)
const { errors, formError, clear, reset, setLocal, fromError, focusFirstInvalid } = useFormErrors(
  ['email', 'bio', 'favorite_categories'],
  { fieldMap: PROFILE_FIELD_MAP },
)

const isDirty = computed(() => isProfileDirty(form, initial.value))
watch(isDirty, (value) => (dirty.value = value), { immediate: true })

function restore() {
  Object.assign(form, cloneSnapshot(initial.value))
  reset()
}

async function submit() {
  if (saving.value || !isDirty.value) return
  const email = form.email.trim()
  const local = {}
  if (!email) local.email = '이메일을 입력해 주세요.'
  else if (!isValidEmail(email)) local.email = '이메일 형식을 확인해 주세요.'
  if (setLocal(local)) return focusFirstInvalid(formEl)

  saving.value = true
  try {
    const data = await updateMe(buildProfilePayload(form))
    auth.setMe(data)
    initial.value = snapshotMe(auth.me)
    restore()
    toast.success('프로필을 저장했어요.')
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
    <FormAlert :message="formError" />

    <FormField
      :model-value="auth.me?.username ?? ''"
      label="아이디"
      name="username"
      autocomplete="username"
      readonly
      hint="아이디는 바꿀 수 없어요."
    />
    <FormField
      v-model="form.email"
      label="이메일"
      type="email"
      name="email"
      autocomplete="email"
      inputmode="email"
      :error="errors.email"
      required
      @update:model-value="clear('email')"
    />
    <FormField
      v-model="form.bio"
      as="textarea"
      label="소개"
      name="bio"
      :rows="4"
      :maxlength="LIMITS.BIO_MAX"
      show-count
      placeholder="좋아하는 책이나 요즘 읽는 책을 들려주세요."
      :error="errors.bio"
      @update:model-value="clear('bio')"
    />
    <CategoryPicker
      v-model="form.categoryIds"
      :error="errors.favorite_categories"
      @update:model-value="clear('favorite_categories')"
    />

    <div class="settings-form__actions">
      <BaseButton variant="ghost" :disabled="!isDirty || saving" @click="restore">
        되돌리기
      </BaseButton>
      <BaseButton type="submit" :loading="saving" :disabled="!isDirty">저장하기</BaseButton>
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
  gap: var(--sp-2);
}

@media (max-width: 480px) {
  .settings-form__actions > * {
    flex: 1;
  }
}
</style>
