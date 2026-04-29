import { get, post, put, del } from '@/utils/request'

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

export interface AddCartParams {
  goodsId: number
  skuId: number
  quantity: number
}

export const getCartList = () => {
  return get<{
    list: CartItem[]
    summary: CartSummary
  }>('/cart/list')
}

export const addToCart = (params: AddCartParams) => {
  return post<{ id: number; quantity: number }>('/cart/add', params)
}

export const updateCartQuantity = (id: number, quantity: number) => {
  return put(`/cart/${id}/quantity`, { quantity })
}

export const toggleCartItem = (id: number, selected: boolean) => {
  return put(`/cart/${id}/select`, { selected })
}

export const toggleAllCartItems = (selected: boolean) => {
  return put('/cart/select-all', { selected })
}

export const removeCartItem = (id: number) => {
  return del(`/cart/${id}`)
}

export const removeSelectedCartItems = () => {
  return del('/cart/selected')
}

export const clearCart = () => {
  return del('/cart/all')
}

export const getCartCount = () => {
  return get<{ count: number }>('/cart/count')
}

export const getCartSummary = () => {
  return get<CartSummary>('/cart/summary')
}

export const checkCartStock = () => {
  return get<{
    hasStock: boolean
    outOfStockItems: {
      id: number
      goodsName: string
      skuName: string
      stock: number
      requested: number
    }[]
  }>('/cart/check-stock')
}

export const checkCartAllergens = () => {
  return get<{
    items: {
      id: number
      goodsName: string
      skuName: string
      allergens: string[]
    }[]
    uniqueAllergens: string[]
  }>('/cart/allergens')
}

export const syncCartToServer = (localCart: AddCartParams[]) => {
  return post('/cart/sync', { items: localCart })
}
