import { getToken, setToken, removeToken, setUserInfo, removeUserInfo } from './storage'
import { get, post } from './request'
import { showToast, showLoading, hideLoading } from './index'

export const getToken = () => {
  return uni.getStorageSync('token')
}

export const isLoggedIn = () => {
  return !!getToken()
}

export const checkLogin = (redirect = true): boolean => {
  if (!isLoggedIn()) {
    if (redirect) {
      uni.navigateTo({
        url: '/pages/login/login'
      })
    }
    return false
  }
  return true
}

export const weixinLogin = async (): Promise<string> => {
  return new Promise((resolve, reject) => {
    uni.login({
      provider: 'weixin',
      success: async (res) => {
        if (res.code) {
          try {
            const data = await post<{ token: string; isNewUser: boolean }>('/auth/weixin-login', {
              code: res.code
            })
            setToken(data.token)
            resolve(data.token)
          } catch (error) {
            reject(error)
          }
        } else {
          reject(new Error('微信登录失败'))
        }
      },
      fail: (err) => {
        reject(err)
      }
    })
  })
}

export const phoneLogin = async (phone: string, code: string): Promise<any> => {
  const data = await post('/auth/phone-login', {
    phone,
    code
  })
  setToken(data.token)
  setUserInfo(data.userInfo)
  return data
}

export const sendSmsCode = async (phone: string, type: 'login' | 'bind' | 'reset') => {
  await post('/auth/send-sms', {
    phone,
    type
  })
  showToast('验证码已发送', 'success')
}

export const bindPhone = async (phone: string, code: string): Promise<any> => {
  const data = await post('/auth/bind-phone', {
    phone,
    code
  })
  setUserInfo(data.userInfo)
  return data
}

export const logout = () => {
  removeToken()
  removeUserInfo()
  uni.clearStorageSync()
  showToast('已退出登录', 'success')
  uni.switchTab({
    url: '/pages/index/index'
  })
}

export const getUserProfile = async () => {
  const data = await get('/user/profile')
  setUserInfo(data)
  return data
}

export const updateUserProfile = async (data: {
  avatar?: string
  nickname?: string
  gender?: number
}) => {
  const result = await put('/user/profile', data)
  setUserInfo(result)
  return result
}

export const getPhoneNumber = async (code: string) => {
  return post('/auth/get-phone-number', { code })
}

export const wxLogin = () => {
  return new Promise<UniApp.LoginRes>((resolve, reject) => {
    uni.login({
      provider: 'weixin',
      success: resolve,
      fail: reject
    })
  })
}

export const getUserInfo = () => {
  return new Promise<UniApp.GetUserInfoRes>((resolve, reject) => {
    uni.getUserInfo({
      provider: 'weixin',
      success: resolve,
      fail: reject
    })
  })
}

export const checkSession = () => {
  return new Promise<void>((resolve, reject) => {
    uni.checkSession({
      success: () => resolve(),
      fail: () => reject()
    })
  })
}
