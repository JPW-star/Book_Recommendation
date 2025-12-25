import { ref, computed } from "vue";
import { defineStore } from "pinia";
import { useRouter } from "vue-router";
import axios from "axios";
import { useAccountStore } from "./accounts";
import { useUserStore } from "./user";

export const useThreadStore = defineStore("thread", () => {
  const threads = ref([]);
  const comments = ref([])
  const topThreads = ref([]);
  const myThreads = ref([]);
  const followersThreads = ref([]);

  const BASE_URL = "http://127.0.0.1:8000/api/v1/threads";
  const router = useRouter();
  const accountStore = useAccountStore()
  const userStore = useUserStore()

  // 댓글 가져오기
  const getComments = function(threadId){
    axios({
      method: "get",
      url: `${BASE_URL}/${threadId}/comments`,
    })
      .then((res) => {
        comments.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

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

  const getMyThreads = function(){
    axios({
      method: "get",
      url: `${BASE_URL}/my/`,
      headers: {
        Authorization: `Token ${accountStore.token}`,
      },
    })
      .then((res) => {
        myThreads.value = res.data;
      })
      .catch((err) => console.log(err.response.data));
  };

  const getFollowersThreads = function(){
    axios({
      method: 'get',
      url: `${BASE_URL}/following/`,
      headers: {
        Authorization: `Token ${accountStore.token}`,
      }
    }).then((res) => {
      followersThreads.value = res.data;
    }).catch(err => console.log(err.response.data))
  }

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
        // 스레드 생성 후 새 뱃지 확인
        userStore.showBadge();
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
      headers: {
        Authorization: `Token ${accountStore.token}`,
      },
    }).then((res) => {
      comments.value.push(res.data)
      router.push({
        name: "threadDetail",
        params: { bookId: bookId, threadId: threadId },
      });
    }).catch(err => console.log(err.response.data));
  };

  const deleteComment = function(commentId){
    axios({
      method: 'delete',
      url:`${BASE_URL}/comments/${commentId}/`,
      headers: {
        Authorization: `Token ${accountStore.token}`,
      },
    }).then((res) => {
      comments.value = comments.value.filter((comment) => {
        return comment.id !== commentId
      })
    }).catch(err => console.log(err.response.data));
  }
  return {
    threads,
    comments,
    topThreads,
    followersThreads,
    BASE_URL,
    getThreads,
    getTopThreads,
    createThread,
    createComment,
    getComments,
    deleteComment,
    getMyThreads,
    myThreads,
    getFollowersThreads
  };
});
