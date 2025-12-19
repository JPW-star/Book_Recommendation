import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";

export const useBookStore = defineStore("book", () => {
  const books = ref([]);
  const categories = ref([]);
  const popularThreads = ref([]);
  const threads = ref([]);

  const loadBooks = function () {
    if (books.value.length != 0) {
      return;
    }

    // books.json 불러오기
    axios({
      method: "get",
      url: "/books.json",
    })
      .then((res) => {
        books.value = res.data;
      })
      .catch((err) => console.log(err.response.data));

    // categories.json 불러오기
    axios({
      method: "get",
      url: "/categories.json",
    })
      .then((res) => {
        categories.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  // threads.json 불러오기
  const loadPopularThreads = function () {
    if (popularThreads.value.length != 0) {
      return;
    }

    axios({
      method: "get",
      url: "/threads.json",
    })
      .then((res) => {
        popularThreads.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  const loadThreads = function () {
    if (threads.value.length != 0) {
      return;
    }

    axios({
      method: "get",
      url: "/threads.json",
    })
      .then((res) => {
        threads.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  return {
    books,
    categories,
    popularThreads,
    threads,
    loadBooks,
    loadPopularThreads,
    loadThreads,
  };
});
