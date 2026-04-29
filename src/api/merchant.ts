import { get, post, put, del } from '@/utils/request'

export interface MerchantInfo {
  id: number
  userId: number
  storeId: number
  storeName: string
  storeLogo: string
  role: 'owner' | 'manager' | 'staff'
  permissions: string[]
  status: 'active' | 'inactive'
  createTime: string
}

export interface MerchantOrder {
  id: number
  orderNo: string
  userId: number
  userName: string
  userPhone: string
  status: string
  statusText: string
  deliveryType: string
  address: {
    name: string
    phone: string
    fullAddress: string
  }
  items: {
    id: number
    goodsName: string
    skuName: string
    price: number
    quantity: number
  }[]
  totalAmount: number
  payAmount: number
  createTime: string
  payTime: string
  remark: string
  canCancel: boolean
  canShip: boolean
  canComplete: boolean
  canRefund: boolean
}

export interface MerchantGoods {
  id: number
  name: string
  image: string
  categoryId: number
  categoryName: string
  price: number
  originalPrice: number
  stock: number
  sales: number
  status: 'on' | 'off'
  sort: number
  isRecommend: boolean
  isHot: boolean
  isNew: boolean
  createTime: string
}

export interface MerchantCoupon {
  id: number
  name: string
  type: string
  discount: number
  amount: number
  minAmount: number
  totalQuantity: number
  usedQuantity: number
  remainQuantity: number
  startTime: string
  endTime: string
  status: 'active' | 'inactive' | 'expired'
  createTime: string
}

export interface MerchantActivity {
  id: number
  name: string
  type: 'seckill' | 'group' | 'discount'
  goodsId: number
  goodsName: string
  originalPrice: number
  activityPrice: number
  totalStock: number
  sellStock: number
  startTime: string
  endTime: string
  status: 'pending' | 'active' | 'ended'
  createTime: string
}

export interface DashboardData {
  today: {
    orders: number
    revenue: number
    newUsers: number
    avgOrderAmount: number
  }
  yesterday: {
    orders: number
    revenue: number
    newUsers: number
    avgOrderAmount: number
  }
  thisWeek: {
    orders: number
    revenue: number
    newUsers: number
    avgOrderAmount: number
  }
  thisMonth: {
    orders: number
    revenue: number
    newUsers: number
    avgOrderAmount: number
  }
  pending: {
    pendingPayment: number
    pendingShipment: number
    pendingReceive: number
    pendingAftersale: number
  }
  hotGoods: {
    id: number
    name: string
    image: string
    sales: number
    revenue: number
  }[]
  recentOrders: MerchantOrder[]
  salesTrend: {
    date: string
    orders: number
    revenue: number
  }[]
}

export const getMerchantInfo = () => {
  return get<MerchantInfo>('/merchant/info')
}

export const getDashboardData = () => {
  return get<DashboardData>('/merchant/dashboard')
}

export const getMerchantOrderList = (params: {
  status?: string
  keyword?: string
  startDate?: string
  endDate?: string
  page: number
  pageSize: number
}) => {
  return get<{
    list: MerchantOrder[]
    total: number
  }>('/merchant/orders', params)
}

export const getMerchantOrderDetail = (orderId: number) => {
  return get<MerchantOrder>(`/merchant/orders/${orderId}`)
}

export const updateOrderStatus = (orderId: number, status: string, reason?: string) => {
  return put(`/merchant/orders/${orderId}/status`, {
    status,
    reason
  })
}

export const shipOrder = (orderId: number, params: {
  courierCompany: string
  trackingNumber: string
}) => {
  return post(`/merchant/orders/${orderId}/ship`, params)
}

export const getMerchantGoodsList = (params: {
  categoryId?: number
  keyword?: string
  status?: 'on' | 'off'
  page: number
  pageSize: number
}) => {
  return get<{
    list: MerchantGoods[]
    total: number
  }>('/merchant/goods', params)
}

export const getMerchantGoodsDetail = (goodsId: number) => {
  return get<MerchantGoods>(`/merchant/goods/${goodsId}`)
}

export const createMerchantGoods = (data: Partial<MerchantGoods>) => {
  return post<{ id: number }>('/merchant/goods', data)
}

export const updateMerchantGoods = (goodsId: number, data: Partial<MerchantGoods>) => {
  return put(`/merchant/goods/${goodsId}`, data)
}

export const toggleGoodsStatus = (goodsId: number) => {
  return put(`/merchant/goods/${goodsId}/toggle-status`)
}

export const deleteMerchantGoods = (goodsId: number) => {
  return del(`/merchant/goods/${goodsId}`)
}

export const getMerchantCouponList = (params: {
  status?: string
  page: number
  pageSize: number
}) => {
  return get<{
    list: MerchantCoupon[]
    total: number
  }>('/merchant/coupons', params)
}

export const createMerchantCoupon = (data: Partial<MerchantCoupon>) => {
  return post<{ id: number }>('/merchant/coupons', data)
}

export const updateMerchantCoupon = (couponId: number, data: Partial<MerchantCoupon>) => {
  return put(`/merchant/coupons/${couponId}`, data)
}

export const toggleCouponStatus = (couponId: number) => {
  return put(`/merchant/coupons/${couponId}/toggle-status`)
}

export const getMerchantActivityList = (params: {
  type?: 'seckill' | 'group' | 'discount'
  status?: string
  page: number
  pageSize: number
}) => {
  return get<{
    list: MerchantActivity[]
    total: number
  }>('/merchant/activities', params)
}

export const createMerchantActivity = (data: Partial<MerchantActivity>) => {
  return post<{ id: number }>('/merchant/activities', data)
}

export const updateMerchantActivity = (activityId: number, data: Partial<MerchantActivity>) => {
  return put(`/merchant/activities/${activityId}`, data)
}

export const stopActivity = (activityId: number) => {
  return put(`/merchant/activities/${activityId}/stop`)
}

export const getSalesStatistics = (params: {
  startDate: string
  endDate: string
  type?: 'day' | 'week' | 'month'
}) => {
  return get<{
    total: {
      orders: number
      revenue: number
      avgOrderAmount: number
      users: number
    }
    trend: {
      date: string
      orders: number
      revenue: number
      newUsers: number
    }[]
    goodsRanking: {
      id: number
      name: string
      image: string
      sales: number
      revenue: number
    }[]
    categoryRanking: {
      id: number
      name: string
      sales: number
      revenue: number
    }[]
  }>('/merchant/statistics/sales', params)
}

export const getUserStatistics = (params: {
  startDate: string
  endDate: string
}) => {
  return get<{
    total: {
      totalUsers: number
      newUsers: number
      activeUsers: number
      orderUsers: number
      conversionRate: string
    }
    trend: {
      date: string
      newUsers: number
      activeUsers: number
      orderUsers: number
    }[]
    distribution: {
      new: number
      active: number
      silent: number
    }
  }>('/merchant/statistics/users', params)
}

export const getOrderStatistics = (params: {
  startDate: string
  endDate: string
}) => {
  return get<{
    total: {
      totalOrders: number
      pendingPayment: number
      pendingShipment: number
      shipped: number
      completed: number
      cancelled: number
      refunded: number
      completionRate: string
      refundRate: string
    }
    trend: {
      date: string
      orders: number
      completed: number
      cancelled: number
      refunded: number
    }[]
    byHour: {
      hour: string
      orders: number
    }[]
    byDay: {
      day: string
      orders: number
    }[]
  }>('/merchant/statistics/orders', params)
}

export const updateStoreSetting = (data: {
  name?: string
  logo?: string
  description?: string
  phone?: string
  address?: string
  businessHours?: any[]
  deliveryRange?: number
  deliveryFee?: number
  freeDeliveryAmount?: number
  selfPickup?: boolean
  delivery?: boolean
}) => {
  return put('/merchant/store/setting', data)
}

export const getStoreSetting = () => {
  return get<{
    id: number
    name: string
    logo: string
    description: string
    phone: string
    province: string
    city: string
    district: string
    address: string
    fullAddress: string
    latitude: number
    longitude: number
    businessHours: {
      day: string
      startTime: string
      endTime: string
    }[]
    deliveryRange: number
    deliveryFee: number
    freeDeliveryAmount: number
    selfPickup: boolean
    delivery: boolean
    createTime: string
  }>('/merchant/store/setting')
}
