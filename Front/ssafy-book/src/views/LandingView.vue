<template>
    <div>
        <h1>LandingView</h1>
        <BestSellers />
        <hr />
        <CategoryBooks />
        <hr />
        <PopularThreads />
    </div>
</template>

<script setup>
import BestSellers from '@/components/Landing/BestSellers.vue';
import CategoryBooks from '@/components/Landing/CategoryBooks.vue';
import PopularThreads from '@/components/Landing/PopularThreads.vue';


</script>

<style scoped></style>