import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";

export const useThreadStore = defineStore("thread", () => {
  const threads = ref([]);
  const topThreads = ref([]);
  const BASE_URL = "http://127.0.0.1:8000/api/v1/threads";

  const getThreads = function () {
    axios({
      method: "get",
      url: `${BASE_URL}/`,
    })
      .then((res) => {
        threads.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  const getTopThreads = function () {
    axios({
      method: "get",
      url: `${BASE_URL}/`,
    })
      .then((res) => {
        topThreads.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };
  return { threads, topThreads, BASE_URL, getThreads, getTopThreads };
});
