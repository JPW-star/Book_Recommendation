<template>
    <div>
        <h1>service name</h1>
        <form>
            <input type="text" placeholder="Search">
            <input type="submit" value="submit">
        </form>
        <p>simple description here</p>

        <div>
            <RouterLink :to="{ name: '' }">Bestseller</RouterLink>
            <RouterLink :to="{ name: '' }">Category</RouterLink>
            <RouterLink :to="{ name: '' }">Thread</RouterLink>
        </div>
    </div>
</template>

<script setup>

</script>

<style scoped></style>