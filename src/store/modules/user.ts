import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getUserInfo, wxLogin, phoneLogin, logout as logoutApi } from '@/api/user'
import { setToken, getToken, removeToken, setUserInfo, getUserInfo, removeUserInfo } from '@/utils/storage'
import { showToast } from '@/utils/index'

export interface UserState {
  token: string | null
  userInfo: any | null
  isLoggedIn: boolean
  isMerchant: boolean
}

export const useUserStore = defineStore('user', () => {
  const token = ref<string | null>(getToken())
  const userInfo = ref<any | null>(getUserInfo())
  const isLoggedIn = ref<boolean>(!!getToken())
  const isMerchant = ref<boolean>(false)

  const userAvatar = computed(() => userInfo.value?.avatar || '')
  const userName = computed(() => userInfo.value?.nickname || '未登录')
  const userPhone = computed(() => userInfo.value?.phone || '')
  const userBalance = computed(() => userInfo.value?.balance || 0)
  const userIntegral = computed(() => userInfo.value?.integral || 0)
  const memberLevel = computed(() => userInfo.value?.memberLevel || 0)
  const memberName = computed(() => userInfo.value?.memberName || '普通会员')

  const setTokenState = (newToken: string) => {
    token.value = newToken
    isLoggedIn.value = true
    setToken(newToken)
  }

  const setUserInfoState = (info: any) => {
    userInfo.value = info
    isMerchant.value = info?.isMerchant || false
    setUserInfo(info)
  }

  const clearUserState = () => {
    token.value = null
    userInfo.value = null
    isLoggedIn.value = false
    isMerchant.value = false
    removeToken()
    removeUserInfo()
  }

  const login = async (loginType: 'weixin' | 'phone', params?: { phone: string; code: string }) => {
    try {
      if (loginType === 'weixin') {
        const result = await wxLogin('')
        setTokenState(result.token)
        
        if (result.userInfo) {
          setUserInfoState(result.userInfo)
        }
        
        return { isNewUser: result.isNewUser }
      } else if (loginType === 'phone' && params) {
        const result = await phoneLogin(params)
        setTokenState(result.token)
        setUserInfoState(result.userInfo)
        return { isNewUser: false }
      }
      return { isNewUser: false }
    } catch (error) {
      throw error
    }
  }

  const fetchUserInfo = async () => {
    if (!isLoggedIn.value) return
    
    try {
      const info = await getUserInfo()
      setUserInfoState(info)
    } catch (error) {
      console.error('获取用户信息失败:', error)
    }
  }

  const logout = async () => {
    try {
      await logoutApi()
    } catch (error) {
      console.error('退出登录API失败:', error)
    }
    
    clearUserState()
    showToast('已退出登录', 'success')
  }

  const checkLogin = () => {
    if (!isLoggedIn.value) {
      uni.navigateTo({
        url: '/pages/login/login'
      })
      return false
    }
    return true
  }

  const updateUserInfo = (info: any) => {
    setUserInfoState({
      ...userInfo.value,
      ...info
    })
  }

  const initFromStorage = () => {
    const storedToken = getToken()
    const storedUserInfo = getUserInfo()
    
    if (storedToken) {
      token.value = storedToken
      isLoggedIn.value = true
    }
    
    if (storedUserInfo) {
      userInfo.value = storedUserInfo
      isMerchant.value = storedUserInfo.isMerchant || false
    }
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isMerchant,
    userAvatar,
    userName,
    userPhone,
    userBalance,
    userIntegral,
    memberLevel,
    memberName,
    setTokenState,
    setUserInfoState,
    clearUserState,
    login,
    fetchUserInfo,
    logout,
    checkLogin,
    updateUserInfo,
    initFromStorage
  }
})
