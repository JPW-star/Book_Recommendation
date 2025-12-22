<template>
  <div>
    <Header />
    <RouterView />
    <Footer />
  </div>
</template>

<script setup>
import Header from '@/components/Header.vue';
import { RouterView } from 'vue-router';
import Footer from './components/Footer.vue';


</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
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