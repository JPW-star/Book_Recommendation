<template>
    <div>
        <div>
            <h2>Thread</h2>
            <ul>
                <li>All</li>
                <li>Follower</li>
            </ul>
            <button>search</button>
        </div>

        <ThreadList />
    </div>
</template>

<script setup>
import ThreadList from '@/components/BookDetail/ThreadList.vue';


</script>

<style scoped></style>