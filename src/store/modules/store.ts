import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getStoreList, getStoreDetail, getNearbyStores, getCurrentStore, selectStore, getStoreGoods, getStoreCategory, checkStoreDelivery } from '@/api/store'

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

export const useStoreStore = defineStore('store', () => {
  const storeList = ref<Store[]>([])
  const currentStore = ref<Store | null>(null)
  const nearbyStores = ref<Store[]>([])
  const storeCategories = ref<{
    id: number
    name: string
    icon: string
    goodsCount: number
  }[]>([])
  const storeGoods = ref<{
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
  }[]>([])
  const loading = ref(false)
  const currentLocation = ref<{
    latitude: number
    longitude: number
  } | null>(null)

  const hasCurrentStore = computed(() => !!currentStore.value)
  const isStoreOpen = computed(() => currentStore.value?.isOpen ?? false)
  const storeName = computed(() => currentStore.value?.name || '')
  const storeLogo = computed(() => currentStore.value?.logo || '')
  const storeAddress = computed(() => currentStore.value?.fullAddress || '')
  const storePhone = computed(() => currentStore.value?.phone || '')
  const deliveryFee = computed(() => currentStore.value?.deliveryFee || 0)
  const freeDeliveryAmount = computed(() => currentStore.value?.freeDeliveryAmount || 0)

  const fetchStoreList = async (params: {
    keyword?: string
    latitude?: number
    longitude?: number
    hasSelfPickup?: boolean
    hasDelivery?: boolean
    sortBy?: 'distance' | 'rating' | 'sales'
    page: number
    pageSize: number
  }) => {
    loading.value = true
    try {
      const result = await getStoreList(params)
      if (params.page === 1) {
        storeList.value = result.list
      } else {
        storeList.value = [...storeList.value, ...result.list]
      }
    } catch (error) {
      console.error('获取门店列表失败:', error)
    } finally {
      loading.value = false
    }
  }

  const fetchStoreDetail = async (id: number) => {
    try {
      const store = await getStoreDetail(id)
      return store
    } catch (error) {
      console.error('获取门店详情失败:', error)
      throw error
    }
  }

  const fetchNearbyStores = async (latitude: number, longitude: number, limit = 10) => {
    try {
      currentLocation.value = { latitude, longitude }
      const stores = await getNearbyStores(latitude, longitude, limit)
      nearbyStores.value = stores
      return stores
    } catch (error) {
      console.error('获取附近门店失败:', error)
      throw error
    }
  }

  const fetchCurrentStore = async () => {
    try {
      const store = await getCurrentStore()
      currentStore.value = store
      return store
    } catch (error) {
      console.error('获取当前门店失败:', error)
      return null
    }
  }

  const selectCurrentStore = async (storeId: number) => {
    try {
      const store = await selectStore(storeId)
      currentStore.value = store
      await fetchStoreCategories()
      return store
    } catch (error) {
      console.error('选择门店失败:', error)
      throw error
    }
  }

  const fetchStoreCategories = async (storeId?: number) => {
    try {
      const id = storeId || currentStore.value?.id
      if (!id) return
      
      const categories = await getStoreCategory(id)
      storeCategories.value = categories
    } catch (error) {
      console.error('获取门店分类失败:', error)
    }
  }

  const fetchStoreGoods = async (params: {
    storeId?: number
    categoryId?: number
    page?: number
    pageSize?: number
  }) => {
    try {
      const storeId = params.storeId || currentStore.value?.id
      if (!storeId) return
      
      const result = await getStoreGoods(
        storeId,
        params.categoryId,
        params.page,
        params.pageSize
      )
      storeGoods.value = result.list
      return result
    } catch (error) {
      console.error('获取门店商品失败:', error)
      throw error
    }
  }

  const checkDelivery = async (storeId: number, latitude: number, longitude: number) => {
    try {
      const result = await checkStoreDelivery(storeId, latitude, longitude)
      return result
    } catch (error) {
      console.error('检查配送范围失败:', error)
      throw error
    }
  }

  const getCurrentLocation = async () => {
    return new Promise<{ latitude: number; longitude: number }>((resolve, reject) => {
      uni.getLocation({
        type: 'gcj02',
        success: (res) => {
          currentLocation.value = {
            latitude: res.latitude,
            longitude: res.longitude
          }
          resolve(currentLocation.value)
        },
        fail: (err) => {
          console.error('获取位置失败:', err)
          reject(err)
        }
      })
    })
  }

  const clearCurrentStore = () => {
    currentStore.value = null
    storeCategories.value = []
    storeGoods.value = []
  }

  const clearStoreList = () => {
    storeList.value = []
    nearbyStores.value = []
  }

  return {
    storeList,
    currentStore,
    nearbyStores,
    storeCategories,
    storeGoods,
    loading,
    currentLocation,
    hasCurrentStore,
    isStoreOpen,
    storeName,
    storeLogo,
    storeAddress,
    storePhone,
    deliveryFee,
    freeDeliveryAmount,
    fetchStoreList,
    fetchStoreDetail,
    fetchNearbyStores,
    fetchCurrentStore,
    selectCurrentStore,
    fetchStoreCategories,
    fetchStoreGoods,
    checkDelivery,
    getCurrentLocation,
    clearCurrentStore,
    clearStoreList
  }
})
