import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";
import { useAccountStore } from "@/stores/accounts";

export const useBookStore = defineStore("book", () => {
  const books = ref([]);
  const topBooks = ref([]);
  const featuredBooks = ref([]); // Re-added
  const categories = ref([]);
  const accountStore = useAccountStore()
  const BASE_URL = "http://127.0.0.1:8000/api/v1/books";

  const getBooks = function () {
    const headers = {}
    if (accountStore.token) {
      headers.Authorization = `Token ${accountStore.token}`
    }
    axios({
      method: "get",
      url: `${BASE_URL}/`,
      headers
    })
      .then((res) => {
        books.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  const getTopBooks = function () {
    axios({
      method: "get",
      url: `${BASE_URL}/top/`,
    })
      .then((res) => {
        topBooks.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  const getFeaturedBooks = function () { // Re-added
    axios({
      method: "get",
      url: `${BASE_URL}/featured/`,
    })
      .then((res) => {
        featuredBooks.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  const getCategories = function () {
    axios({
      method: "get",
      url: `${BASE_URL}/categories/`,
    })
      .then((res) => {
        categories.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };
  return {
    books,
    topBooks,
    featuredBooks, // Re-added
    categories,
    BASE_URL,
    getBooks,
    getTopBooks,
    getFeaturedBooks, // Re-added
    getCategories,
  };
});
