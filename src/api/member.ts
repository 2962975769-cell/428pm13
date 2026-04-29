import { get, post, put } from '@/utils/request'

export interface MemberLevel {
  id: number
  name: string
  level: number
  minIntegral: number
  maxIntegral: number
  icon: string
  color: string
  privileges: MemberPrivilege[]
  discount: number
  freeShipping: boolean
  freeShippingAmount: number
  extraIntegral: number
  birthdayCoupon: boolean
}

export interface MemberPrivilege {
  id: number
  name: string
  description: string
  icon: string
  type: 'discount' | 'free_shipping' | 'extra_integral' | 'birthday' | 'service'
}

export interface MemberInfo {
  id: number
  userId: number
  levelId: number
  levelName: string
  level: number
  integral: number
  totalIntegral: number
  nextLevelIntegral: number
  nextLevelName: string
  progress: number
  joinTime: string
  lastConsumeTime: string
  consumeCount: number
  consumeAmount: number
  level: MemberLevel
}

export interface IntegralGoods {
  id: number
  name: string
  image: string
  integral: number
  price: number
  stock: number
  sales: number
  description: string
}

export interface IntegralLog {
  id: number
  userId: number
  type: 'income' | 'expense'
  amount: number
  balance: number
  source: string
  description: string
  createTime: string
}

export const getMemberInfo = () => {
  return get<MemberInfo>('/member/info')
}

export const getMemberLevelList = () => {
  return get<MemberLevel[]>('/member/levels')
}

export const getMemberLevelDetail = (levelId: number) => {
  return get<MemberLevel>(`/member/levels/${levelId}`)
}

export const getIntegralGoodsList = (page: number, pageSize: number) => {
  return get<{
    list: IntegralGoods[]
    total: number
  }>('/member/integral-goods', { page, pageSize })
}

export const getIntegralGoodsDetail = (id: number) => {
  return get<IntegralGoods>(`/member/integral-goods/${id}`)
}

export const exchangeIntegralGoods = (id: number, quantity: number, addressId: number) => {
  return post<{
    orderId: number
    orderNo: string
  }>('/member/exchange', {
    goodsId: id,
    quantity,
    addressId
  })
}

export const getIntegralLogList = (page: number, pageSize: number, type?: 'income' | 'expense') => {
  return get<{
    list: IntegralLog[]
    total: number
  }>('/member/integral-log', {
    page,
    pageSize,
    type
  })
}

export const getIntegralRules = () => {
  return get<{
    rules: {
      name: string
      description: string
      integral: number
      type: 'consume' | 'sign' | 'share' | 'review' | 'other'
    }[]
  }>('/member/integral-rules')
}

export const signIn = () => {
  return post<{
    signed: boolean
    integral: number
    continuousDays: number
    totalDays: number
    todaySigned: boolean
    nextSignIntegral: number
  }>('/member/sign-in')
}

export const getSignInStatus = () => {
  return get<{
    todaySigned: boolean
    continuousDays: number
    totalDays: number
    thisMonthSignDays: number
    signRecords: {
      date: string
      signed: boolean
      integral: number
    }[]
  }>('/member/sign-in/status')
}

export const getMemberStatistics = () => {
  return get<{
    totalIntegral: number
    availableIntegral: number
    totalConsume: number
    totalOrders: number
    levelName: string
    joinDays: number
    nextLevel: {
      name: string
      needIntegral: number
      progress: number
    }
  }>('/member/statistics')
}

export const useIntegral = (orderId: number, amount: number) => {
  return post('/member/use-integral', {
    orderId,
    amount
  })
}

export const refundIntegral = (orderId: number) => {
  return post('/member/refund-integral', {
    orderId
  })
}

export const getBirthdayCoupon = () => {
  return get<{
    available: boolean
    coupon?: {
      id: number
      name: string
      amount: number
      minAmount: number
      expireDate: string
    }
  }>('/member/birthday-coupon')
}

export const getMemberGrowth = () => {
  return get<{
    currentLevel: {
      name: string
      icon: string
      integral: number
    }
    nextLevel: {
      name: string
      icon: string
      needIntegral: number
    }
    progress: number
    growthHistory: {
      date: string
      type: string
      description: string
      integral: number
    }[]
  }>('/member/growth')
}
