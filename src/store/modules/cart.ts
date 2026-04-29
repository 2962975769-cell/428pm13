import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getCartList, addToCart, updateCartQuantity, toggleCartItem, toggleAllCartItems, removeCartItem, removeSelectedCartItems, clearCart, getCartSummary, getCartCount, checkCartStock, checkCartAllergens } from '@/api/cart'
import { setCartList, getCartList as getLocalCartList } from '@/utils/storage'

export interface CartItem {
  id: number
  goodsId: number
  goodsName: string
  goodsImage: string
  skuId: number
  skuName: string
  skuSpecs: string
  price: number
  originalPrice: number
  quantity: number
  stock: number
  selected: boolean
  allergens: string[]
  isExpiringSoon: boolean
}

export interface CartSummary {
  totalCount: number
  totalPrice: number
  selectedCount: number
  selectedPrice: number
  discount: number
  finalPrice: number
}

export const useCartStore = defineStore('cart', () => {
  const cartList = ref<CartItem[]>([])
  const summary = ref<CartSummary>({
    totalCount: 0,
    totalPrice: 0,
    selectedCount: 0,
    selectedPrice: 0,
    discount: 0,
    finalPrice: 0
  })
  const isAllSelected = ref(false)

  const selectedItems = computed(() => cartList.value.filter(item => item.selected))
  const totalCount = computed(() => cartList.value.reduce((sum, item) => sum + item.quantity, 0))
  const selectedCount = computed(() => selectedItems.value.reduce((sum, item) => sum + item.quantity, 0))
  const totalPrice = computed(() => cartList.value.reduce((sum, item) => sum + item.price * item.quantity, 0))
  const selectedPrice = computed(() => selectedItems.value.reduce((sum, item) => sum + item.price * item.quantity, 0))
  const hasSelectedItems = computed(() => selectedCount.value > 0)
  const cartCount = computed(() => cartList.value.length)

  const fetchCartList = async () => {
    try {
      const result = await getCartList()
      cartList.value = result.list
      summary.value = result.summary
      updateAllSelectedStatus()
    } catch (error) {
      console.error('获取购物车列表失败:', error)
    }
  }

  const addToCartStore = async (goodsId: number, skuId: number, quantity: number = 1) => {
    try {
      const result = await addToCart({ goodsId, skuId, quantity })
      await fetchCartList()
      updateTabBarBadge()
      return result
    } catch (error) {
      throw error
    }
  }

  const updateQuantity = async (id: number, quantity: number) => {
    try {
      await updateCartQuantity(id, quantity)
      const item = cartList.value.find(i => i.id === id)
      if (item) {
        item.quantity = quantity
      }
      await fetchSummary()
    } catch (error) {
      throw error
    }
  }

  const toggleItem = async (id: number, selected: boolean) => {
    try {
      await toggleCartItem(id, selected)
      const item = cartList.value.find(i => i.id === id)
      if (item) {
        item.selected = selected
      }
      updateAllSelectedStatus()
      await fetchSummary()
    } catch (error) {
      throw error
    }
  }

  const toggleAll = async (selected: boolean) => {
    try {
      await toggleAllCartItems(selected)
      cartList.value.forEach(item => {
        item.selected = selected
      })
      isAllSelected.value = selected
      await fetchSummary()
    } catch (error) {
      throw error
    }
  }

  const removeItem = async (id: number) => {
    try {
      await removeCartItem(id)
      const index = cartList.value.findIndex(i => i.id === id)
      if (index > -1) {
        cartList.value.splice(index, 1)
      }
      updateAllSelectedStatus()
      await fetchSummary()
      updateTabBarBadge()
    } catch (error) {
      throw error
    }
  }

  const removeSelected = async () => {
    try {
      await removeSelectedCartItems()
      cartList.value = cartList.value.filter(item => !item.selected)
      isAllSelected.value = false
      await fetchSummary()
      updateTabBarBadge()
    } catch (error) {
      throw error
    }
  }

  const clear = async () => {
    try {
      await clearCart()
      cartList.value = []
      summary.value = {
        totalCount: 0,
        totalPrice: 0,
        selectedCount: 0,
        selectedPrice: 0,
        discount: 0,
        finalPrice: 0
      }
      isAllSelected.value = false
      updateTabBarBadge()
    } catch (error) {
      throw error
    }
  }

  const fetchSummary = async () => {
    try {
      const result = await getCartSummary()
      summary.value = result
    } catch (error) {
      console.error('获取购物车摘要失败:', error)
    }
  }

  const fetchCount = async () => {
    try {
      const result = await getCartCount()
      updateTabBarBadge()
      return result.count
    } catch (error) {
      console.error('获取购物车数量失败:', error)
      return 0
    }
  }

  const checkStock = async () => {
    try {
      return await checkCartStock()
    } catch (error) {
      throw error
    }
  }

  const checkAllergens = async () => {
    try {
      return await checkCartAllergens()
    } catch (error) {
      throw error
    }
  }

  const updateAllSelectedStatus = () => {
    if (cartList.value.length === 0) {
      isAllSelected.value = false
      return
    }
    isAllSelected.value = cartList.value.every(item => item.selected)
  }

  const updateTabBarBadge = () => {
    const count = totalCount.value
    if (count > 0) {
      uni.setTabBarBadge({
        index: 2,
        text: count > 99 ? '99+' : String(count)
      })
    } else {
      uni.removeTabBarBadge({
        index: 2
      })
    }
  }

  const syncLocalCartToServer = async () => {
    const localCart = getLocalCartList()
    if (localCart.length > 0) {
      for (const item of localCart) {
        try {
          await addToCartStore(item.goodsId, item.skuId, item.quantity)
        } catch (error) {
          console.error('同步本地购物车失败:', error)
        }
      }
      setCartList([])
    }
  }

  const initFromStorage = () => {
    const localCart = getLocalCartList()
    if (localCart.length > 0) {
      cartList.value = localCart
      updateTabBarBadge()
    }
  }

  return {
    cartList,
    summary,
    isAllSelected,
    selectedItems,
    totalCount,
    selectedCount,
    totalPrice,
    selectedPrice,
    hasSelectedItems,
    cartCount,
    fetchCartList,
    addToCartStore,
    updateQuantity,
    toggleItem,
    toggleAll,
    removeItem,
    removeSelected,
    clear,
    fetchSummary,
    fetchCount,
    checkStock,
    checkAllergens,
    syncLocalCartToServer,
    initFromStorage
  }
})
