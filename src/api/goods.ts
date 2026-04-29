import { get, post } from '@/utils/request'

export interface GoodsCategory {
  id: number
  name: string
  icon: string
  sort: number
  children?: GoodsCategory[]
}

export interface GoodsItem {
  id: number
  name: string
  image: string
  images: string[]
  price: number
  originalPrice: number
  stock: number
  sales: number
  unit: string
  categoryId: number
  categoryName: string
  brandId: number
  brandName: string
  description: string
  details: string
  isNew: boolean
  isHot: boolean
  isRecommend: boolean
  allergens: string[]
  expireDate: string
  isExpiringSoon: boolean
  createTime: string
  specs: GoodsSpec[]
  skus: GoodsSku[]
}

export interface GoodsSpec {
  id: number
  name: string
  values: string[]
}

export interface GoodsSku {
  id: number
  goodsId: number
  name: string
  specs: string
  price: number
  originalPrice: number
  stock: number
  image: string
}

export interface GoodsQuery {
  keyword?: string
  categoryId?: number
  brandId?: number
  isNew?: boolean
  isHot?: boolean
  isRecommend?: boolean
  sortField?: 'price' | 'sales' | 'createTime'
  sortOrder?: 'asc' | 'desc'
  page: number
  pageSize: number
}

export const getCategoryList = () => {
  return get<GoodsCategory[]>('/goods/categories')
}

export const getCategoryGoods = (categoryId: number, page: number, pageSize: number) => {
  return get<{ list: GoodsItem[]; total: number }>('/goods/category-goods', {
    categoryId,
    page,
    pageSize
  })
}

export const getGoodsDetail = (id: number) => {
  return get<GoodsItem>(`/goods/${id}`)
}

export const getGoodsList = (query: GoodsQuery) => {
  return get<{ list: GoodsItem[]; total: number }>('/goods/list', query)
}

export const getRecommendGoods = (limit = 10) => {
  return get<GoodsItem[]>('/goods/recommend', { limit })
}

export const getHotGoods = (limit = 10) => {
  return get<GoodsItem[]>('/goods/hot', { limit })
}

export const getNewGoods = (limit = 10) => {
  return get<GoodsItem[]>('/goods/new', { limit })
}

export const getPersonalizedRecommend = (limit = 10) => {
  return get<GoodsItem[]>('/goods/personalized', { limit })
}

export const searchGoods = (keyword: string, query?: Partial<GoodsQuery>) => {
  return get<{ list: GoodsItem[]; total: number }>('/goods/search', {
    keyword,
    ...query
  })
}

export const getSearchSuggestions = (keyword: string) => {
  return get<string[]>('/goods/search-suggestions', { keyword })
}

export const getSimilarGoods = (goodsId: number, limit = 6) => {
  return get<GoodsItem[]>(`/goods/${goodsId}/similar`, { limit })
}

export const getGoodsReviews = (goodsId: number, page: number, pageSize: number) => {
  return get<{ list: any[]; total: number }>(`/goods/${goodsId}/reviews`, {
    page,
    pageSize
  })
}

export const checkStock = (skuId: number, quantity: number) => {
  return get<{ available: boolean; availableStock: number }>('/goods/check-stock', {
    skuId,
    quantity
  })
}

export const getGoodsSku = (goodsId: number, specs: string) => {
  return get<GoodsSku>(`/goods/${goodsId}/sku`, { specs })
}

export const getGoodsAllergens = (goodsId: number) => {
  return get<{
    allergens: string[]
    warnings: string[]
  }>(`/goods/${goodsId}/allergens`)
}

export const getGoodsExpireWarning = (goodsId: number) => {
  return get<{
    isExpiringSoon: boolean
    expireDate: string
    daysRemaining: number
    warningLevel: 'normal' | 'warning' | 'danger'
  }>(`/goods/${goodsId}/expire-warning`)
}

export const getGoodsByBarcode = (barcode: string) => {
  return get<GoodsItem | null>('/goods/barcode', { barcode })
}
