import { get, post, put, del } from '@/utils/request'

export interface UserInfo {
  id: number
  nickname: string
  avatar: string
  phone: string
  gender: number
  birthday: string
  balance: number
  integral: number
  memberLevel: number
  memberName: string
  isMerchant: boolean
}

export interface LoginParams {
  phone: string
  code: string
}

export interface WxLoginParams {
  code: string
}

export interface BindPhoneParams {
  phone: string
  code: string
}

export const getUserInfo = () => {
  return get<UserInfo>('/user/info')
}

export const updateUserInfo = (data: Partial<UserInfo>) => {
  return put<UserInfo>('/user/info', data)
}

export const wxLogin = (code: string) => {
  return post<{ token: string; isNewUser: boolean; userInfo?: UserInfo }>('/auth/wx-login', { code })
}

export const phoneLogin = (params: LoginParams) => {
  return post<{ token: string; userInfo: UserInfo }>('/auth/phone-login', params)
}

export const sendSmsCode = (phone: string, type: 'login' | 'bind' | 'reset') => {
  return post('/auth/send-sms', { phone, type })
}

export const bindPhone = (params: BindPhoneParams) => {
  return post<UserInfo>('/user/bind-phone', params)
}

export const getWxPhoneNumber = (code: string) => {
  return post<{ phone: string }>('/auth/wx-phone', { code })
}

export const logout = () => {
  return post('/auth/logout')
}

export const getBrowseHistory = () => {
  return get<any[]>('/user/browse-history')
}

export const addBrowseHistory = (goodsId: number) => {
  return post('/user/browse-history', { goodsId })
}

export const clearBrowseHistory = () => {
  return del('/user/browse-history')
}

export const getSearchHistory = () => {
  return get<string[]>('/user/search-history')
}

export const addSearchHistory = (keyword: string) => {
  return post('/user/search-history', { keyword })
}

export const clearSearchHistory = () => {
  return del('/user/search-history')
}

export const getBalance = () => {
  return get<{ balance: number; freezeBalance: number }>('/user/balance')
}

export const getBalanceLog = (page: number, pageSize: number) => {
  return get<{ list: any[]; total: number }>('/user/balance-log', { page, pageSize })
}

export const getIntegral = () => {
  return get<{ integral: number; totalIntegral: number }>('/user/integral')
}

export const getIntegralLog = (page: number, pageSize: number) => {
  return get<{ list: any[]; total: number }>('/user/integral-log', { page, pageSize })
}

export const getFavoriteList = (page: number, pageSize: number) => {
  return get<{ list: any[]; total: number }>('/user/favorite', { page, pageSize })
}

export const toggleFavorite = (goodsId: number) => {
  return post<{ isFavorite: boolean }>('/user/favorite/toggle', { goodsId })
}

export const checkFavorite = (goodsId: number) => {
  return get<{ isFavorite: boolean }>('/user/favorite/check', { goodsId })
}

export const getFootprintList = (page: number, pageSize: number) => {
  return get<{ list: any[]; total: number }>('/user/footprint', { page, pageSize })
}

export const deleteFootprint = (ids: number[]) => {
  return del('/user/footprint', { ids })
}

export const clearFootprint = () => {
  return del('/user/footprint/all')
}
