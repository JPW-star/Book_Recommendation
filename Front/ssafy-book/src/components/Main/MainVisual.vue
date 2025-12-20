<template>
    <div class="home-main-visual">
        <!-- left -->
        <div class="left">
            <h1 class="logo">Book the Garden</h1>
            <form class="search">
                <input type="text" placeholder="Search">
                <input type="submit" value="submit">
            </form>
            <p class="description">
                simple description here
            </p>
        </div>

        <!-- right -->
        <div class="right books">
            <RouterLink :to="{ name: 'bestseller' }" class="book best">Bestseller</RouterLink>
            <RouterLink :to="{ name: 'category', params: { id: 0 } }" class="book category">Category</RouterLink>
            <RouterLink :to="{ name: 'thread' }" class="book thread">Thread</RouterLink>
        </div>
    </div>
</template>

<script setup>

</script>

<style scoped></style>