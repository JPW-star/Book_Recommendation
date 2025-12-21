<template>
    <div>
        <hr>
        <MainVisual />
        <hr>
        <Bestseller />
        <hr>
        <Categories />
        <hr>
        <ThreadList />
        <hr>
    </div>
</template>

<script setup>
import Bestseller from '@/components/Main/Bestseller.vue';
import Categories from '@/components/Main/Categories.vue';
import MainVisual from '@/components/Main/MainVisual.vue';
import ThreadList from '@/components/Main/Thread/ThreadList.vue'


</script>

<style scoped></style>