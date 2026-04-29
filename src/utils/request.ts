import { getToken } from './auth'
import { showToast, showLoading, hideLoading } from './index'

export interface RequestConfig {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  data?: any
  header?: Record<string, string>
  loading?: boolean
  toastError?: boolean
}

export interface Response<T = any> {
  code: number
  message: string
  data: T
}

const BASE_URL = 'https://api.snack-shop.com/api'

const request = async <T = any>(config: RequestConfig): Promise<T> => {
  const { url, method = 'GET', data, header = {}, loading = true, toastError = true } = config
  
  if (loading) {
    showLoading()
  }
  
  const token = getToken()
  if (token) {
    header['Authorization'] = `Bearer ${token}`
  }
  header['Content-Type'] = 'application/json'
  
  try {
    const res = await uni.request({
      url: `${BASE_URL}${url}`,
      method,
      data,
      header
    })
    
    if (loading) {
      hideLoading()
    }
    
    const response = res.data as Response<T>
    
    if (response.code === 200) {
      return response.data
    } else if (response.code === 401) {
      uni.clearStorageSync()
      uni.reLaunch({
        url: '/pages/login/login'
      })
      throw new Error('登录已过期，请重新登录')
    } else {
      if (toastError) {
        showToast(response.message || '请求失败', 'error')
      }
      throw new Error(response.message)
    }
  } catch (error) {
    if (loading) {
      hideLoading()
    }
    if (toastError) {
      showToast('网络错误，请稍后重试', 'error')
    }
    throw error
  }
}

export const get = <T = any>(url: string, data?: any, config?: Partial<RequestConfig>) => {
  return request<T>({ url, method: 'GET', data, ...config })
}

export const post = <T = any>(url: string, data?: any, config?: Partial<RequestConfig>) => {
  return request<T>({ url, method: 'POST', data, ...config })
}

export const put = <T = any>(url: string, data?: any, config?: Partial<RequestConfig>) => {
  return request<T>({ url, method: 'PUT', data, ...config })
}

export const del = <T = any>(url: string, data?: any, config?: Partial<RequestConfig>) => {
  return request<T>({ url, method: 'DELETE', data, ...config })
}

export const uploadFile = (filePath: string, url = '/upload', name = 'file') => {
  return new Promise<string>((resolve, reject) => {
    const token = getToken()
    
    uni.uploadFile({
      url: `${BASE_URL}${url}`,
      filePath,
      name,
      header: token ? { 'Authorization': `Bearer ${token}` } : {},
      success: (res) => {
        if (res.statusCode === 200) {
          const data = JSON.parse(res.data)
          if (data.code === 200) {
            resolve(data.data.url)
          } else {
            reject(new Error(data.message))
          }
        } else {
          reject(new Error('上传失败'))
        }
      },
      fail: (err) => {
        reject(err)
      }
    })
  })
}
