<script setup>
/**
 * 회원가입 (명세 §4.2 POST /auth/register/). 가벼운 클라이언트 검증 후 서버 검증 결과를 필드별로 보여 준다.
 * 성공하면 바로 로그인 상태가 되고 safeRedirect(route.query.redirect) 로 이동한다.
 */
import { computed, reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import { useToast } from '@/composables/useToast'
import { useAuthStore } from '@/stores/auth'
import { LIMITS } from '@/utils/constants'
import { safeRedirect } from '@/utils/redirect'
import BaseButton from '@/components/common/BaseButton.vue'
import FormField from '@/components/common/FormField.vue'
import AuthLayout from '@/components/auth/AuthLayout.vue'
import FormAlert from '@/components/auth/FormAlert.vue'
import GoogleSignInButton from '@/components/auth/GoogleSignInButton.vue'
import { PASSWORD_MIN, validateSignUp } from '@/components/auth/formErrors'
import { useFormErrors } from '@/components/auth/useFormErrors'

const SUBTITLE = '나만의 독서 정원을 가꿔 보세요.\n읽은 책이 꽃으로 피어나요.'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const toast = useToast()

const formEl = ref(null)
const form = reactive({ username: '', email: '', password1: '', password2: '' })
const submitting = ref(false)
const { errors, formError, clear, setLocal, fromError, focusFirstInvalid } = useFormErrors([
  'username',
  'email',
  'password1',
  'password2',
])

const signinTo = computed(() => ({
  name: 'signin',
  query: route.query.redirect ? { redirect: route.query.redirect } : {},
}))

async function submit() {
  if (submitting.value) return
  if (setLocal(validateSignUp(form))) return focusFirstInvalid(formEl)

  submitting.value = true
  try {
    const user = await auth.register({
      username: form.username.trim(),
      email: form.email.trim(),
      password1: form.password1,
      password2: form.password2,
    })
    toast.success(`환영해요, ${user.username}님! 정원에 첫 씨앗을 심었어요 🌱`)
    router.replace(safeRedirect(route.query.redirect))
  } catch (err) {
    fromError(err)
    focusFirstInvalid(formEl)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <AuthLayout title="회원가입" :subtitle="SUBTITLE">
    <form ref="formEl" class="auth-form" novalidate @submit.prevent="submit">
      <FormAlert :message="formError" />

      <FormField
        v-model="form.username"
        label="아이디"
        name="username"
        autocomplete="username"
        autocapitalize="none"
        spellcheck="false"
        :maxlength="LIMITS.USERNAME_MAX"
        :hint="`${LIMITS.USERNAME_MIN}~${LIMITS.USERNAME_MAX}자, 영문·숫자·밑줄(_)만 쓸 수 있어요.`"
        :error="errors.username"
        required
        @update:model-value="clear('username')"
      />
      <FormField
        v-model="form.email"
        label="이메일"
        type="email"
        name="email"
        autocomplete="email"
        inputmode="email"
        placeholder="you@example.com"
        :error="errors.email"
        required
        @update:model-value="clear('email')"
      />
      <FormField
        v-model="form.password1"
        label="비밀번호"
        type="password"
        name="password1"
        autocomplete="new-password"
        :hint="`${PASSWORD_MIN}자 이상, 너무 흔하거나 아이디와 비슷한 비밀번호는 쓸 수 없어요.`"
        :error="errors.password1"
        required
        @update:model-value="clear('password1')"
      />
      <FormField
        v-model="form.password2"
        label="비밀번호 확인"
        type="password"
        name="password2"
        autocomplete="new-password"
        :error="errors.password2"
        required
        @update:model-value="clear('password2')"
      />

      <BaseButton type="submit" size="lg" block :loading="submitting">가입하기</BaseButton>
    </form>

    <GoogleSignInButton text="signup_with" />

    <template #footer>
      이미 계정이 있으신가요?<RouterLink :to="signinTo">로그인하기</RouterLink>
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
