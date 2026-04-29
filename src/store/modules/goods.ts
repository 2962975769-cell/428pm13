import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getCategoryList, getGoodsDetail, getRecommendGoods, getHotGoods, getNewGoods, getPersonalizedRecommend, searchGoods, getSearchSuggestions, getSimilarGoods } from '@/api/goods'
import { addBrowseHistory, getBrowseHistory as getLocalBrowseHistory } from '@/utils/storage'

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
  specs: {
    id: number
    name: string
    values: string[]
  }[]
  skus: {
    id: number
    goodsId: number
    name: string
    specs: string
    price: number
    originalPrice: number
    stock: number
    image: string
  }[]
}

export const useGoodsStore = defineStore('goods', () => {
  const categoryList = ref<GoodsCategory[]>([])
  const currentCategory = ref<GoodsCategory | null>(null)
  const currentGoods = ref<GoodsItem | null>(null)
  const goodsList = ref<GoodsItem[]>([])
  const recommendGoods = ref<GoodsItem[]>([])
  const hotGoods = ref<GoodsItem[]>([])
  const newGoods = ref<GoodsItem[]>([])
  const personalizedGoods = ref<GoodsItem[]>([])
  const similarGoods = ref<GoodsItem[]>([])
  const browseHistory = ref<{
    id: number
    name: string
    image: string
    price: number
    categoryId: number
    browseTime: number
  }[]>([])
  const searchHistory = ref<string[]>([])
  const searchSuggestions = ref<string[]>([])
  const loading = ref(false)
  const total = ref(0)

  const hasBrowseHistory = computed(() => browseHistory.value.length > 0)
  const hasSearchHistory = computed(() => searchHistory.value.length > 0)

  const fetchCategoryList = async () => {
    try {
      const categories = await getCategoryList()
      categoryList.value = categories
    } catch (error) {
      console.error('获取分类列表失败:', error)
    }
  }

  const fetchGoodsDetail = async (id: number) => {
    try {
      const goods = await getGoodsDetail(id)
      currentGoods.value = goods
      
      addBrowseHistory({
        id: goods.id,
        name: goods.name,
        image: goods.image,
        price: goods.price,
        categoryId: goods.categoryId
      })
      
      await fetchBrowseHistory()
      
      return goods
    } catch (error) {
      console.error('获取商品详情失败:', error)
      throw error
    }
  }

  const fetchRecommendGoods = async (limit = 10) => {
    try {
      const goods = await getRecommendGoods(limit)
      recommendGoods.value = goods
    } catch (error) {
      console.error('获取推荐商品失败:', error)
    }
  }

  const fetchHotGoods = async (limit = 10) => {
    try {
      const goods = await getHotGoods(limit)
      hotGoods.value = goods
    } catch (error) {
      console.error('获取热门商品失败:', error)
    }
  }

  const fetchNewGoods = async (limit = 10) => {
    try {
      const goods = await getNewGoods(limit)
      newGoods.value = goods
    } catch (error) {
      console.error('获取新品商品失败:', error)
    }
  }

  const fetchPersonalizedRecommend = async (limit = 10) => {
    try {
      const goods = await getPersonalizedRecommend(limit)
      personalizedGoods.value = goods
    } catch (error) {
      console.error('获取个性化推荐失败:', error)
    }
  }

  const fetchSimilarGoods = async (goodsId: number, limit = 6) => {
    try {
      const goods = await getSimilarGoods(goodsId, limit)
      similarGoods.value = goods
    } catch (error) {
      console.error('获取相似商品失败:', error)
    }
  }

  const searchGoodsList = async (params: {
    keyword: string
    categoryId?: number
    brandId?: number
    minPrice?: number
    maxPrice?: number
    sortField?: 'price' | 'sales' | 'rating' | 'createTime'
    sortOrder?: 'asc' | 'desc'
    page?: number
    pageSize?: number
  }) => {
    loading.value = true
    try {
      const result = await searchGoods(params.keyword, {
        categoryId: params.categoryId,
        brandId: params.brandId,
        minPrice: params.minPrice,
        maxPrice: params.maxPrice,
        sortField: params.sortField,
        sortOrder: params.sortOrder,
        page: params.page || 1,
        pageSize: params.pageSize || 10
      })
      
      if ((params.page || 1) === 1) {
        goodsList.value = result.list
      } else {
        goodsList.value = [...goodsList.value, ...result.list]
      }
      total.value = result.total
      
      return result
    } catch (error) {
      console.error('搜索商品失败:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const fetchSearchSuggestions = async (keyword: string) => {
    try {
      const suggestions = await getSearchSuggestions(keyword)
      searchSuggestions.value = suggestions
    } catch (error) {
      console.error('获取搜索建议失败:', error)
    }
  }

  const fetchBrowseHistory = async () => {
    try {
      const history = getLocalBrowseHistory()
      browseHistory.value = history
    } catch (error) {
      console.error('获取浏览历史失败:', error)
    }
  }

  const clearBrowseHistory = () => {
    browseHistory.value = []
  }

  const addSearchHistory = (keyword: string) => {
    const index = searchHistory.value.indexOf(keyword)
    if (index > -1) {
      searchHistory.value.splice(index, 1)
    }
    searchHistory.value.unshift(keyword)
    if (searchHistory.value.length > 10) {
      searchHistory.value.pop()
    }
  }

  const clearSearchHistory = () => {
    searchHistory.value = []
  }

  const setCurrentCategory = (category: GoodsCategory | null) => {
    currentCategory.value = category
  }

  const clearCurrentGoods = () => {
    currentGoods.value = null
  }

  const clearGoodsList = () => {
    goodsList.value = []
    total.value = 0
  }

  return {
    categoryList,
    currentCategory,
    currentGoods,
    goodsList,
    recommendGoods,
    hotGoods,
    newGoods,
    personalizedGoods,
    similarGoods,
    browseHistory,
    searchHistory,
    searchSuggestions,
    loading,
    total,
    hasBrowseHistory,
    hasSearchHistory,
    fetchCategoryList,
    fetchGoodsDetail,
    fetchRecommendGoods,
    fetchHotGoods,
    fetchNewGoods,
    fetchPersonalizedRecommend,
    fetchSimilarGoods,
    searchGoodsList,
    fetchSearchSuggestions,
    fetchBrowseHistory,
    clearBrowseHistory,
    addSearchHistory,
    clearSearchHistory,
    setCurrentCategory,
    clearCurrentGoods,
    clearGoodsList
  }
})
