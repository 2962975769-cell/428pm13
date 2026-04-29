import { get } from '@/utils/request'

export interface SearchResult {
  goods: {
    list: any[]
    total: number
  }
  stores: {
    list: any[]
    total: number
  }
  categories: {
    id: number
    name: string
    goodsCount: number
  }[]
  brands: {
    id: number
    name: string
    logo: string
    goodsCount: number
  }[]
}

export interface SearchSuggestion {
  keyword: string
  type: 'keyword' | 'goods' | 'category' | 'brand'
  id?: number
  image?: string
  price?: number
}

export interface HotKeyword {
  id: number
  keyword: string
  sort: number
  isHot: boolean
}

export const search = (keyword: string, options?: {
  type?: 'all' | 'goods' | 'stores'
  categoryId?: number
  brandId?: number
  minPrice?: number
  maxPrice?: number
  sortField?: 'price' | 'sales' | 'rating' | 'createTime'
  sortOrder?: 'asc' | 'desc'
  page?: number
  pageSize?: number
}) => {
  return get<SearchResult>('/search', {
    keyword,
    ...options
  })
}

export const getSearchSuggestions = (keyword: string, limit = 10) => {
  return get<SearchSuggestion[]>('/search/suggestions', {
    keyword,
    limit
  })
}

export const getHotKeywords = () => {
  return get<HotKeyword[]>('/search/hot-keywords')
}

export const getSearchHistory = () => {
  return get<string[]>('/search/history')
}

export const clearSearchHistory = () => {
  return get('/search/clear-history')
}

export const searchGoods = (keyword: string, options?: {
  categoryId?: number
  brandId?: number
  minPrice?: number
  maxPrice?: number
  isNew?: boolean
  isHot?: boolean
  isRecommend?: boolean
  sortField?: 'price' | 'sales' | 'rating' | 'createTime'
  sortOrder?: 'asc' | 'desc'
  page?: number
  pageSize?: number
}) => {
  return get<{
    list: any[]
    total: number
    filters: {
      categories: {
        id: number
        name: string
        count: number
      }[]
      brands: {
        id: number
        name: string
        count: number
      }[]
      priceRanges: {
        min: number
        max: number
        label: string
      }[]
    }
  }>('/search/goods', {
    keyword,
    ...options
  })
}

export const searchStores = (keyword: string, options?: {
  latitude?: number
  longitude?: number
  hasSelfPickup?: boolean
  hasDelivery?: boolean
  sortField?: 'distance' | 'rating' | 'sales'
  sortOrder?: 'asc' | 'desc'
  page?: number
  pageSize?: number
}) => {
  return get<{
    list: any[]
    total: number
  }>('/search/stores', {
    keyword,
    ...options
  })
}

export const getSearchRecommendations = () => {
  return get<{
    keywords: string[]
    goods: any[]
    categories: {
      id: number
      name: string
      icon: string
    }[]
  }>('/search/recommendations')
}

export const getRelatedKeywords = (keyword: string) => {
  return get<string[]>('/search/related', {
    keyword
  })
}

export const getSearchTrends = () => {
  return get<{
    date: string
    keywords: {
      keyword: string
      trend: 'up' | 'down' | 'stable'
      change: number
    }[]
  }>('/search/trends')
}
