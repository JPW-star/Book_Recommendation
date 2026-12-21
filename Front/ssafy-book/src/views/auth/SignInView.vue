<script setup>
/**
 * 로그인 (명세 §4.2 POST /auth/login/). 성공하면 safeRedirect(route.query.redirect) 로 돌아간다.
 * 401 invalid_credentials 는 폼 위 알림 상자, 필드 에러는 각 FormField 에 보여 준다.
 */
import { computed, reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import { safeRedirect } from '@/utils/redirect'
import BaseButton from '@/components/common/BaseButton.vue'
import FormField from '@/components/common/FormField.vue'
import AuthLayout from '@/components/auth/AuthLayout.vue'
import FormAlert from '@/components/auth/FormAlert.vue'
import GoogleSignInButton from '@/components/auth/GoogleSignInButton.vue'
import { useFormErrors } from '@/components/auth/useFormErrors'

const SUBTITLE = '다시 돌아오신 것을 환영해요.\n책 여정을 이어 가세요.'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const toast = useToast()

const formEl = ref(null)
const form = reactive({ username: '', password: '' })
const submitting = ref(false)
const { errors, formError, clear, setLocal, fromError, focusFirstInvalid } = useFormErrors([
  'username',
  'password',
])

const signupTo = computed(() => ({
  name: 'signup',
  query: route.query.redirect ? { redirect: route.query.redirect } : {},
}))

async function submit() {
  if (submitting.value) return
  const username = form.username.trim()
  const local = {}
  if (!username) local.username = '아이디를 입력해 주세요.'
  if (!form.password) local.password = '비밀번호를 입력해 주세요.'
  if (setLocal(local)) return focusFirstInvalid(formEl)

  submitting.value = true
  try {
    const user = await auth.login({ username, password: form.password })
    toast.success(`${user.username}님, 다시 만나서 반가워요!`)
    router.replace(safeRedirect(route.query.redirect))
  } catch (err) {
    fromError(err)
    form.password = ''
    focusFirstInvalid(formEl)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <AuthLayout title="로그인" :subtitle="SUBTITLE">
    <form ref="formEl" class="auth-form" novalidate @submit.prevent="submit">
      <FormAlert :message="formError" />

      <FormField
        v-model="form.username"
        label="아이디"
        name="username"
        autocomplete="username"
        autocapitalize="none"
        spellcheck="false"
        placeholder="아이디를 입력하세요"
        :error="errors.username"
        required
        @update:model-value="clear('username')"
      />
      <FormField
        v-model="form.password"
        label="비밀번호"
        type="password"
        name="password"
        autocomplete="current-password"
        placeholder="비밀번호를 입력하세요"
        :error="errors.password"
        required
        @update:model-value="clear('password')"
      />

      <BaseButton type="submit" size="lg" block :loading="submitting">로그인</BaseButton>
    </form>

    <GoogleSignInButton text="signin_with" />

    <template #footer>
      계정이 없으신가요?<RouterLink :to="signupTo">회원가입하기</RouterLink>
    </template>
  </AuthLayout>
</template>

<style scoped>
.auth-form {
  display: flex;
  flex-direction: column;
  gap: var(--sp-5);
}

.auth-form :deep(.btn) {
  margin-top: var(--sp-2);
}
</style>
