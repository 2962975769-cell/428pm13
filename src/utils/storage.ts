const STORAGE_KEYS = {
  TOKEN: 'token',
  USER_INFO: 'user_info',
  CART_LIST: 'cart_list',
  ADDRESS_LIST: 'address_list',
  BROWSE_HISTORY: 'browse_history',
  SEARCH_HISTORY: 'search_history',
  MEMBER_INFO: 'member_info',
  COUPON_LIST: 'coupon_list'
} as const

export type StorageKeys = typeof STORAGE_KEYS

export const setStorage = (key: string, value: any) => {
  try {
    uni.setStorageSync(key, JSON.stringify(value))
  } catch (error) {
    console.error('Storage set error:', error)
  }
}

export const getStorage = <T = any>(key: string, defaultValue?: T): T | null => {
  try {
    const value = uni.getStorageSync(key)
    if (value) {
      return JSON.parse(value) as T
    }
    return defaultValue || null
  } catch (error) {
    console.error('Storage get error:', error)
    return defaultValue || null
  }
}

export const removeStorage = (key: string) => {
  try {
    uni.removeStorageSync(key)
  } catch (error) {
    console.error('Storage remove error:', error)
  }
}

export const clearStorage = () => {
  try {
    uni.clearStorageSync()
  } catch (error) {
    console.error('Storage clear error:', error)
  }
}

export const getStorageInfo = () => {
  try {
    return uni.getStorageInfoSync()
  } catch (error) {
    console.error('Storage info error:', error)
    return null
  }
}

export const setToken = (token: string) => {
  setStorage(STORAGE_KEYS.TOKEN, token)
}

export const getToken = () => {
  return getStorage<string>(STORAGE_KEYS.TOKEN)
}

export const removeToken = () => {
  removeStorage(STORAGE_KEYS.TOKEN)
}

export const setUserInfo = (userInfo: any) => {
  setStorage(STORAGE_KEYS.USER_INFO, userInfo)
}

export const getUserInfo = () => {
  return getStorage<any>(STORAGE_KEYS.USER_INFO)
}

export const removeUserInfo = () => {
  removeStorage(STORAGE_KEYS.USER_INFO)
}

export const setCartList = (cartList: any[]) => {
  setStorage(STORAGE_KEYS.CART_LIST, cartList)
}

export const getCartList = () => {
  return getStorage<any[]>(STORAGE_KEYS.CART_LIST, [])
}

export const setBrowseHistory = (history: any[]) => {
  setStorage(STORAGE_KEYS.BROWSE_HISTORY, history)
}

export const getBrowseHistory = () => {
  return getStorage<any[]>(STORAGE_KEYS.BROWSE_HISTORY, [])
}

export const addBrowseHistory = (goods: any) => {
  const history = getBrowseHistory()
  const index = history.findIndex((item: any) => item.id === goods.id)
  
  if (index > -1) {
    history.splice(index, 1)
  }
  
  history.unshift({
    id: goods.id,
    name: goods.name,
    image: goods.image,
    price: goods.price,
    categoryId: goods.categoryId,
    browseTime: Date.now()
  })
  
  if (history.length > 20) {
    history.pop()
  }
  
  setBrowseHistory(history)
}

export const setSearchHistory = (history: string[]) => {
  setStorage(STORAGE_KEYS.SEARCH_HISTORY, history)
}

export const getSearchHistory = () => {
  return getStorage<string[]>(STORAGE_KEYS.SEARCH_HISTORY, [])
}

export const addSearchHistory = (keyword: string) => {
  const history = getSearchHistory()
  const index = history.indexOf(keyword)
  
  if (index > -1) {
    history.splice(index, 1)
  }
  
  history.unshift(keyword)
  
  if (history.length > 10) {
    history.pop()
  }
  
  setSearchHistory(history)
}

export const setMemberInfo = (memberInfo: any) => {
  setStorage(STORAGE_KEYS.MEMBER_INFO, memberInfo)
}

export const getMemberInfo = () => {
  return getStorage<any>(STORAGE_KEYS.MEMBER_INFO)
}

export const setAddressList = (addressList: any[]) => {
  setStorage(STORAGE_KEYS.ADDRESS_LIST, addressList)
}

export const getAddressList = () => {
  return getStorage<any[]>(STORAGE_KEYS.ADDRESS_LIST, [])
}
