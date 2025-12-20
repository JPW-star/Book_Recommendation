import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";

export const useBookStore = defineStore("book", () => {
  const books = ref([]);
  const topBooks = ref([]);
  const BASE_URL = "http://127.0.0.1:8000/api/v1/books";

  const getBooks = function () {
    axios({
      method: "get",
      url: `${BASE_URL}/`,
    })
      .then((res) => {
        books.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  const getTopBooks = function () {
    axios({
      method: "get",
      url: `${BASE_URL}/`,
    })
      .then((res) => {
        topBooks.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };
  return { books, topBooks, BASE_URL, getBooks, getTopBooks };
});
