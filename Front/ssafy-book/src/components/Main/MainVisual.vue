<template>
    <div class="home-main-visual">
        <!-- left -->
        <div class="left">
            <h1 class="logo">Book the Garden</h1>
            <form @submit.prevent="search">
                <input type="text" placeholder="Search" class="search-box" v-model="searchText">
                <input type="submit" value="search">
            </form>
            <p class="description">
                simple description here
            </p>
        </div>

        <!-- right -->
        <div class="right books">
            <RouterLink :to="{ name: 'bestseller' }" class="book best">Bestseller</RouterLink>
            <RouterLink :to="{ name: 'category', params: { id: 0 } }" class="book category">Category</RouterLink>
            <RouterLink :to="{ name: 'thread' }" class="book thread">Thread</RouterLink>
        </div>
    </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';
import { ref } from 'vue';
import { useRouter } from 'vue-router';

const searchText = ref('')
const router = useRouter()


const search = function () {
    router.push({ name: 'search', query: { target: searchText.value } })
}
</script>

<style scoped></style>