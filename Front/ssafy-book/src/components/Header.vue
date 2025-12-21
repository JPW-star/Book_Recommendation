<template>
    <div class="header">
        <h1>
            <RouterLink :to="{ name: 'main' }">Logo</RouterLink>
        </h1>
        <nav>
            <RouterLink :to="{ name: 'bestseller' }">Bestseller</RouterLink>
            <RouterLink :to="{ name: 'category' }">Category</RouterLink>
            <RouterLink :to="{ name: 'thread' }">Thread</RouterLink>
            <RouterLink :to="{ name: '' }">AI 추천</RouterLink>
        </nav>
        <input type="text" placeholder="Search">
        <RouterLink v-if="!accountStore.isLogin" :to="{ name: 'signin' }">Sign In</RouterLink>
        <RouterLink v-if="!accountStore.isLogin" :to="{ name: 'signup' }">Sign Up</RouterLink>
        <RouterLink :to="{ name: 'profile' }">Profile</RouterLink>
        <button @click.prevent="logOut" v-if="accountStore.isLogin">Logout</button>

    </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';
import { useAccountStore } from '@/stores/accounts';

const accountStore = useAccountStore()

const logOut = function () {
    accountStore.logOut()
}


</script>

<style scoped></style>