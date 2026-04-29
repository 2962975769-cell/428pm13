import dayjs from 'dayjs'

export * from './request'
export * from './storage'
export * from './auth'
export * from './validate'
export * from './format'

export const showToast = (title: string, icon: 'success' | 'error' | 'loading' | 'none' = 'none', duration = 2000) => {
  uni.showToast({
    title,
    icon,
    duration
  })
}

export const showLoading = (title = '加载中...') => {
  uni.showLoading({
    title,
    mask: true
  })
}

export const hideLoading = () => {
  uni.hideLoading()
}

export const showModal = (content: string, title = '提示') => {
  return new Promise<boolean>((resolve) => {
    uni.showModal({
      title,
      content,
      success: (res) => {
        resolve(res.confirm)
      }
    })
  })
}

export const navigateTo = (url: string) => {
  uni.navigateTo({
    url
  })
}

export const redirectTo = (url: string) => {
  uni.redirectTo({
    url
  })
}

export const switchTab = (url: string) => {
  uni.switchTab({
    url
  })
}

export const navigateBack = (delta = 1) => {
  uni.navigateBack({
    delta
  })
}

export const getCurrentPage = () => {
  const pages = getCurrentPages()
  return pages[pages.length - 1]
}

export const debounce = <T extends (...args: any[]) => any>(fn: T, delay = 300) => {
  let timer: ReturnType<typeof setTimeout> | null = null
  
  return function (this: unknown, ...args: Parameters<T>) {
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      fn.apply(this, args)
      timer = null
    }, delay)
  }
}

export const throttle = <T extends (...args: any[]) => any>(fn: T, delay = 300) => {
  let lastTime = 0
  
  return function (this: unknown, ...args: Parameters<T>) {
    const now = Date.now()
    if (now - lastTime >= delay) {
      fn.apply(this, args)
      lastTime = now
    }
  }
}

export const copyToClipboard = (data: string) => {
  return new Promise<void>((resolve, reject) => {
    uni.setClipboardData({
      data,
      success: () => resolve(),
      fail: (err) => reject(err)
    })
  })
}

export const makePhoneCall = (phoneNumber: string) => {
  return new Promise<void>((resolve, reject) => {
    uni.makePhoneCall({
      phoneNumber,
      success: () => resolve(),
      fail: (err) => reject(err)
    })
  })
}

export const getSystemInfo = () => {
  return new Promise<UniApp.GetSystemInfoResult>((resolve) => {
    uni.getSystemInfo({
      success: (res) => resolve(res)
    })
  })
}

export const checkUpdate = () => {
  const updateManager = uni.getUpdateManager()
  
  updateManager.onUpdateReady(() => {
    uni.showModal({
      title: '更新提示',
      content: '新版本已经准备好，是否重启应用？',
      success: (res) => {
        if (res.confirm) {
          updateManager.applyUpdate()
        }
      }
    })
  })
  
  updateManager.onUpdateFailed(() => {
    showToast('新版本下载失败，请稍后重试', 'error')
  })
}
