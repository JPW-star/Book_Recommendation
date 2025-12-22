import { ref, computed } from "vue";
import { defineStore } from "pinia";
import { useRouter } from "vue-router";
import axios from "axios";
import { useAccountStore } from "./accounts";

export const useThreadStore = defineStore("thread", () => {
  const threads = ref([]);
  const topThreads = ref([]);
  const BASE_URL = "http://127.0.0.1:8000/api/v1/threads";
  const router = useRouter();
  const accountStore = useAccountStore()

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
      url: `${BASE_URL}/top/`,
    })
      .then((res) => {
        topThreads.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  const createThread = function (payload) {
    const { title, content, bookId, readDate } = payload;

    axios({
      method: "post",
      url: `${BASE_URL}/`,
      data: {
        title: title,
        content: content,
        book: bookId,
      },
      headers: {
        Authorization: `Token ${accountStore.token}`,
      },
    })
      .then((res) => {
        router.push({ name: "thread" });
      })
      .catch((err) => console.log(err.response.data));
  };

  const createComment = function (payload) {
    const { content, threadId, bookId } = payload;

    axios({
      method: "post",
      url: `${BASE_URL}/${threadId}/comments/`,
      data: {
        content: content,
      },
    }).then((res) => {
      console.log('댓글 등록')
      router.push({
        name: "threadDetail",
        params: { bookId: bookId, threadId: threadId },
      });
    });
  };
  return {
    threads,
    topThreads,
    BASE_URL,
    getThreads,
    getTopThreads,
    createThread,
    createComment,
  };
});
