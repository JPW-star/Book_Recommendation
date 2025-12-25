<template>
  <div>
    <Header />
    <RouterView />
    <Footer />
    <BadgeAchievementModal />
  </div>
</template>

<script setup>
import Header from '@/components/Header.vue';
import { RouterView } from 'vue-router';
import Footer from './components/Footer.vue';
import { useBookStore } from './stores/book';
import { onMounted } from 'vue';
import BadgeAchievementModal from './components/Profile/BadgeAchievementModal.vue';

const bookStore = useBookStore()

onMounted(() => {
  if (bookStore.books.length === 0) {
    bookStore.getBooks()
  }
})


</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  word-break: keep-all
}

a {
  color: inherit;
  text-decoration: none;
}

li {
  list-style: none;
}

body {
  line-height: 1;
  color: #333;
}
</style>