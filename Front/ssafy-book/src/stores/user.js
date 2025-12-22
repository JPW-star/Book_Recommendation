import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";
import { useAccountStore } from "@/stores/accounts";

export const useUserStore = defineStore("user", () => {
  const BASE_URL = "http://127.0.0.1:8000/api/v1/books";
  const accountStore = useAccountStore()
  const followings = ref([]);
  const users = ref([]);

  const getFollowings = function () {
    axios({});
  };

  const getUsers = function(){
    axios({
        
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
      book.liked = !book.liked
      book.liked = res.data.liked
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
      thread.liked = !thread.liked
      thread.liked = res.data.liked
    }).catch(err => console.log(err.response.data))
  }

  return { BASE_URL, likeBooks, likeThread };
}, {persist: true});
