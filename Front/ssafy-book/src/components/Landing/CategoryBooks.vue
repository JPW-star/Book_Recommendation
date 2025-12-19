<template>
    <div>
        <h2>Category Books</h2>
        <ul v-for="category in bookStore.categories" :key="category.pk">
            <li style="cursor: pointer;" @click="goToBookList(category.pk)">{{ category.fields.name }}</li>
        </ul>
    </div>
</template>

<script setup>
import { useBookStore } from '@/stores/book';
import { onMounted } from 'vue';
import { useRouter } from 'vue-router';

const bookStore = useBookStore()
const router = useRouter()

onMounted(() => {
    bookStore.loadBooks()
})

const goToBookList = function (categoryPk) {
    router.push({
        name: 'bookList',
        query: { category: categoryPk }
    })
}
</script>

<style scoped></style>