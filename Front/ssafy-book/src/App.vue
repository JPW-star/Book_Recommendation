<template>
  <div>
    <nav>
      <RouterLink :to="{ name: 'landing' }">Home</RouterLink> |
      <RouterLink :to="{ name: 'bookList' }">BookList</RouterLink> |
      <RouterLink :to="{ name: 'threads' }">Threads</RouterLink>
    </nav>
    <RouterView />
  </div>
</template>

<script setup>
import { RouterLink, RouterView } from 'vue-router';


</script>

<style scoped></style>