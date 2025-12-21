<template>
    <div>
        <div class="left">
            <Description />
        </div>

        <div class="right">
            <h2>회원가입</h2>
            <form @submit.prevent=signUp>
                <label for="username">아이디: </label>
                <input type="text" id="username" v-model.trim="username" required><br>

                <label for="password1">비밀번호: </label>
                <input type="password" id="password1" v-model.trim="password1" required><br>

                <label for="password2">비밀번호 확인: </label>
                <input type="password" id="password2" v-model.trim="password2" required><br>

                <label for="email">이메일: </label>
                <input type="email" id="email" v-model.trim="email"><br>

                <input type="submit" value="회원가입">
            </form>
        </div>
    </div>
</template>

<script setup>
import { useAccountStore } from '@/stores/accounts';
import Description from '@/components/Auth/Description.vue';
import { ref } from 'vue';

const accountStore = useAccountStore()

const username = ref('')
const password1 = ref('')
const password2 = ref('')
const email = ref('')


const signUp = function () {
    const payload = {
        username: username.value,
        password1: password1.value,
        password2: password2.value,
        email: email.value,
    }

    accountStore.signUp(payload)
}
</script>

<style scoped></style>