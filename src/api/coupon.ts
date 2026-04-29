import { get, post, put, del } from '@/utils/request'

export type CouponType = 'discount' | 'full_reduction' | 'free_shipping'
export type CouponStatus = 'unused' | 'used' | 'expired'
export type CouponScope = 'all' | 'category' | 'goods'

export interface Coupon {
  id: number
  name: string
  type: CouponType
  typeText: string
  discount: number
  amount: number
  minAmount: number
  scope: CouponScope
  scopeText: string
  scopeIds: number[]
  totalQuantity: number
  usedQuantity: number
  remainQuantity: number
  perLimit: number
  startTime: string
  endTime: string
  validityDays: number
  isReceive: boolean
  receiveCount: number
  description: string
  image: string
  createTime: string
}

export interface UserCoupon {
  id: number
  couponId: number
  couponName: string
  type: CouponType
  typeText: string
  discount: number
  amount: number
  minAmount: number
  status: CouponStatus
  statusText: string
  receiveTime: string
  useTime: string
  expireTime: string
  orderId: number
  orderNo: string
  coupon: Coupon
}

export const getCouponList = (status?: CouponStatus, page?: number, pageSize?: number) => {
  return get<{
    list: UserCoupon[]
    total: number
  }>('/coupon/user-list', {
    status,
    page,
    pageSize
  })
}

export const getAvailableCouponList = (page?: number, pageSize?: number) => {
  return get<{
    list: Coupon[]
    total: number
  }>('/coupon/available', {
    page,
    pageSize
  })
}

export const receiveCoupon = (couponId: number) => {
  return post<{
    success: boolean
    userCouponId: number
  }>('/coupon/receive', {
    couponId
  })
}

export const getCouponDetail = (couponId: number) => {
  return get<Coupon>(`/coupon/${couponId}`)
}

export const getOrderAvailableCoupons = (orderAmount: number, goodsIds?: number[]) => {
  return get<UserCoupon[]>(`/coupon/order-available`, {
    orderAmount,
    goodsIds
  })
}

export const useCoupon = (orderId: number, userCouponId: number) => {
  return post('/coupon/use', {
    orderId,
    userCouponId
  })
}

export const returnCoupon = (orderId: number) => {
  return post('/coupon/return', {
    orderId
  })
}

export const getCouponStatistics = () => {
  return get<{
    unused: number
    used: number
    expired: number
    total: number
  }>('/coupon/statistics')
}

export const checkCouponValidity = (userCouponId: number, orderAmount: number, goodsIds?: number[]) => {
  return get<{
    valid: boolean
    discount: number
    message: string
  }>('/coupon/check-validity', {
    userCouponId,
    orderAmount,
    goodsIds
  })
}

export const getRecommendedCoupons = () => {
  return get<Coupon[]>('/coupon/recommended')
}

export const getCategoryCoupons = (categoryId: number) => {
  return get<Coupon[]>('/coupon/category', {
    categoryId
  })
}

export const getGoodsCoupons = (goodsId: number) => {
  return get<{
    available: Coupon[]
    received: UserCoupon[]
  }>('/coupon/goods', {
    goodsId
  })
}

export const getCouponCenterList = (page: number, pageSize: number) => {
  return get<{
    list: Coupon[]
    total: number
    categories: {
      id: number
      name: string
      count: number
    }[]
  }>('/coupon/center', {
    page,
    pageSize
  })
}
