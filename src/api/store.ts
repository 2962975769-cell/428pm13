import { get, post } from '@/utils/request'

export interface Store {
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
  distance: number
  distanceText: string
  businessHours: {
    day: string
    startTime: string
    endTime: string
  }[]
  isOpen: boolean
  deliveryRange: number
  deliveryFee: number
  freeDeliveryAmount: number
  selfPickup: boolean
  delivery: boolean
  rating: number
  ratingCount: number
  createTime: string
}

export interface StoreQuery {
  keyword?: string
  latitude?: number
  longitude?: number
  hasSelfPickup?: boolean
  hasDelivery?: boolean
  sortBy?: 'distance' | 'rating' | 'sales'
  page: number
  pageSize: number
}

export interface StoreGoods {
  id: number
  storeId: number
  goodsId: number
  name: string
  image: string
  price: number
  originalPrice: number
  stock: number
  sales: number
  isRecommend: boolean
}

export const getStoreList = (query: StoreQuery) => {
  return get<{
    list: Store[]
    total: number
  }>('/store/list', query)
}

export const getStoreDetail = (id: number) => {
  return get<Store>(`/store/${id}`)
}

export const getNearbyStores = (latitude: number, longitude: number, limit = 10) => {
  return get<Store[]>('/store/nearby', {
    latitude,
    longitude,
    limit
  })
}

export const getCurrentStore = () => {
  return get<Store | null>('/store/current')
}

export const selectStore = (storeId: number) => {
  return post<Store>('/store/select', { storeId })
}

export const getStoreGoods = (storeId: number, categoryId?: number, page?: number, pageSize?: number) => {
  return get<{
    list: StoreGoods[]
    total: number
    categories: {
      id: number
      name: string
      goodsCount: number
    }[]
  }>('/store/goods', {
    storeId,
    categoryId,
    page,
    pageSize
  })
}

export const getStoreCategory = (storeId: number) => {
  return get<{
    id: number
    name: string
    icon: string
    goodsCount: number
  }[]>(`/store/${storeId}/categories`)
}

export const searchStoreGoods = (storeId: number, keyword: string, page?: number, pageSize?: number) => {
  return get<{
    list: StoreGoods[]
    total: number
  }>('/store/search-goods', {
    storeId,
    keyword,
    page,
    pageSize
  })
}

export const checkStoreDelivery = (storeId: number, latitude: number, longitude: number) => {
  return get<{
    canDelivery: boolean
    deliveryFee: number
    freeDeliveryAmount: number
    estimatedTime: string
  }>('/store/check-delivery', {
    storeId,
    latitude,
    longitude
  })
}

export const getStoreBusinessHours = (storeId: number) => {
  return get<{
    isOpen: boolean
    currentStatus: string
    businessHours: {
      day: string
      dayText: string
      startTime: string
      endTime: string
      isOpen: boolean
    }[]
    nextOpenTime: string
  }>(`/store/${storeId}/business-hours`)
}

export const getStoreReviews = (storeId: number, page: number, pageSize: number) => {
  return get<{
    list: any[]
    total: number
    statistics: {
      rating: number
      totalCount: number
      goodCount: number
      mediumCount: number
      badCount: number
      tags: {
        name: string
        count: number
      }[]
    }
  }>(`/store/${storeId}/reviews`, {
    page,
    pageSize
  })
}

export const getStoreActivities = (storeId: number) => {
  return get<{
    coupons: any[]
    seckill: any[]
    group: any[]
    discount: any[]
  }>(`/store/${storeId}/activities`)
}

export const getStoreStatistics = (storeId: number) => {
  return get<{
    rating: number
    ratingCount: number
    totalSales: number
    totalOrders: number
    averageDeliveryTime: string
    positiveRate: string
  }>(`/store/${storeId}/statistics`)
}

export const getStoreFavorites = (page: number, pageSize: number) => {
  return get<{
    list: Store[]
    total: number
  }>('/store/favorites', {
    page,
    pageSize
  })
}

export const toggleStoreFavorite = (storeId: number) => {
  return post<{
    isFavorite: boolean
  }>('/store/favorite/toggle', {
    storeId
  })
}
