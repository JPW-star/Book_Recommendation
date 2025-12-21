import { ref, computed } from "vue";
import { defineStore } from "pinia";
import axios from "axios";

export const useUserStore = defineStore("user", () => {
  const BASE_URL = "http://127.0.0.1:8000/api/v1/threads";
  const followings = ref([]);
  const users = ref([]);

  const getFollowings = function () {
    axios({});
  };

  const getUsers = function(){
    axios({
        
    })
  }

  return { BASE_URL };
});
