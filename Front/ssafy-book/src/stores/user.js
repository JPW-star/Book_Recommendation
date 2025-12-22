import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";
import { useAccountStore } from "@/stores/accounts";

export const useUserStore = defineStore("user", () => {
  const BASE_URL = "http://127.0.0.1:8000/api/v1/books";
  const accountStore = useAccountStore()
  const followings = ref([]);
  const user = ref(null);

  const getFollowings = function () {
    axios({});
  };

  const getUser = function(){
    const headers = {}
    if (accountStore.token) {
      headers.Authorization = `Token ${accountStore.token}`
  }

    axios({
        method: 'get',
        url: `http://127.0.0.1:8000/dj-rest-auth/user/`,
        headers,
    }).then(res => {
      user.value= res.data
    }).catch(err => {
      console.log(err.response.data)
    })
  }

  const likeBooks = function(book){
    axios({
      method: 'post',
      url: `${BASE_URL}/${book.id}/likes/`,
      headers: {
        Authorization: `Token ${accountStore.token}`,
      },
    }).then((res) => {
      console.log(book)
      book.is_liked = !book.is_liked
      book.is_liked = res.data.liked
    }).catch(err => console.log(err.response.data))
  } 

  const likeThread = function(thread){
    axios({
      method: 'post',
      url: `${BASE_URL}/${thread.id}/likes/`,
      headers: {
        Authorization: `Token ${accountStore.token}`,
      },
    }).then((res) => {
      thread.is_liked = !thread.is_liked
      thread.is_liked = res.data.liked
    }).catch(err => console.log(err.response.data))
  }

  return { BASE_URL, likeBooks, likeThread, getUser, user };
}, {persist: true});
