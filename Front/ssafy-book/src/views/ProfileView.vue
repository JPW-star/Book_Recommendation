<template>
    <div v-if="profileUser">
        <User :username="profileUser" />
        <!-- <Thread :threads=""/> -->
    </div>
</template>

<script setup>
import Thread from '@/components/Profile.vue/Thread.vue';
import User from '@/components/Profile.vue/User.vue';
import { useUserStore } from '@/stores/user';
import { onMounted, computed, watch, ref } from 'vue';
import { useRoute } from 'vue-router';

const userStore = useUserStore()
const route = useRoute()

const profileUser = computed(() => {
    console.log(route.params.name)
    return route.params.name
})
</script>

<style scoped></style>