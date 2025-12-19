<template>
    <div class="header">
        <h1>
            <RouterLink :to="{ name: 'main' }">Logo</RouterLink>
        </h1>
        <nav>
            <RouterLink :to="{ name: '' }">Bestseller</RouterLink>
            <RouterLink :to="{ name: '' }">Category</RouterLink>
            <RouterLink :to="{ name: '' }">Thread</RouterLink>
            <RouterLink :to="{ name: '' }">AI 추천</RouterLink>
        </nav>
        <input type="text" placeholder="Search">
        <RouterLink :to="{ name: 'signin' }">Sign In</RouterLink>
        <RouterLink :to="{ name: 'signup' }">Sign Up</RouterLink>
        <RouterLink :to="{ name: '' }">Profile</RouterLink>
    </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';
</script>

<style scoped></style>