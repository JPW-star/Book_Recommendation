<template>
    <div v-for="thread in props.threads">
        <h4>
            <RouterLink :to="{ name: 'threadDetail', params: { threadId: thread.pk } }">
                {{ thread.fields.title }}
            </RouterLink>
        </h4>
        <p>{{ thread.fields.content }}</p>
        <hr />
    </div>
</template>

<script setup>
import { RouterLink } from 'vue-router';
const props = defineProps({
    threads: Array,
})

</script>

<style scoped></style>