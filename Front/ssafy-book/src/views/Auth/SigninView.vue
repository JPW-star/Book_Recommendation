<template>
    <div>
        <div class="left">
            <Description />
        </div>
        <div class="right">
            <h2>로그인</h2>
            <form @submit.prevent=signIn>
                <input type="text" placeholder="Username" v-model="username">
                <input type="password" placeholder="Password" v-model="password">
                <input type="submit" value="Login">
            </form>
        </div>
    </div>
</template>

<script setup>
import Description from '@/components/Auth/Description.vue';
import { ref } from 'vue';
import { useAccountStore } from '@/stores/accounts';

const accountStore = useAccountStore()
const username = ref('')
const password = ref('')

const signIn = function () {
    const payload = {
        username: username.value,
        password: password.value,
    }
    accountStore.signIn(payload)
}
</script>

<style scoped></style>