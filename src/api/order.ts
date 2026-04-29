import { get, post, put, del } from '@/utils/request'

export type OrderStatus = 'pending_payment' | 'pending_shipment' | 'shipped' | 'completed' | 'cancelled' | 'refunded'

export interface OrderAddress {
  id: number
  name: string
  phone: string
  province: string
  city: string
  district: string
  detail: string
}

export interface OrderItem {
  id: number
  orderId: number
  goodsId: number
  goodsName: string
  goodsImage: string
  skuId: number
  skuName: string
  skuSpecs: string
  price: number
  quantity: number
  totalPrice: number
  allergens: string[]
}

export interface Order {
  id: number
  orderNo: string
  userId: number
  storeId: number
  storeName: string
  status: OrderStatus
  statusText: string
  deliveryType: 'self_pickup' | 'delivery'
  address: OrderAddress
  items: OrderItem[]
  goodsCount: number
  goodsTotal: number
  deliveryFee: number
  packageFee: number
  discount: number
  couponDiscount: number
  integralDiscount: number
  totalAmount: number
  payAmount: number
  payMethod: 'wechat' | 'alipay' | 'balance'
  payTime: string
  shipTime: string
  receiveTime: string
  completeTime: string
  cancelTime: string
  cancelReason: string
  remark: string
  createTime: string
  tracking: OrderTracking[]
  canCancel: boolean
  canPay: boolean
  canReceive: boolean
  canReview: boolean
  canAftersale: boolean
}

export interface OrderTracking {
  id: number
  orderId: number
  status: string
  statusText: string
  description: string
  operator: string
  createTime: string
}

export interface OrderQuery {
  status?: OrderStatus
  page: number
  pageSize: number
}

export interface CreateOrderParams {
  cartIds: number[]
  addressId?: number
  deliveryType: 'self_pickup' | 'delivery'
  storeId?: number
  couponId?: number
  useIntegral: boolean
  integralAmount?: number
  remark?: string
}

export interface OrderPayment {
  orderId: number
  payMethod: 'wechat' | 'alipay' | 'balance'
  payAmount: number
  payParams?: any
}

export const createOrder = (params: CreateOrderParams) => {
  return post<{
    orderId: number
    orderNo: string
    totalAmount: number
  }>('/order/create', params)
}

export const getOrderList = (query: OrderQuery) => {
  return get<{
    list: Order[]
    total: number
  }>('/order/list', query)
}

export const getOrderDetail = (orderId: number) => {
  return get<Order>(`/order/${orderId}`)
}

export const cancelOrder = (orderId: number, reason: string) => {
  return put(`/order/${orderId}/cancel`, { reason })
}

export const payOrder = (params: OrderPayment) => {
  return post<{
    success: boolean
    payUrl?: string
    payParams?: any
  }>('/order/pay', params)
}

export const confirmReceive = (orderId: number) => {
  return put(`/order/${orderId}/receive`)
}

export const deleteOrder = (orderId: number) => {
  return del(`/order/${orderId}`)
}

export const getOrderStatusCount = () => {
  return get<{
    pendingPayment: number
    pendingShipment: number
    shipped: number
    completed: number
  }>('/order/status-count')
}

export const getOrderTracking = (orderId: number) => {
  return get<OrderTracking[]>(`/order/${orderId}/tracking`)
}

export const getOrderByNo = (orderNo: string) => {
  return get<Order>(`/order/by-no`, { orderNo })
}

export const getOrderPreview = (params: {
  cartIds: number[]
  addressId?: number
  deliveryType: 'self_pickup' | 'delivery'
  storeId?: number
  couponId?: number
  useIntegral: boolean
}) => {
  return post<{
    items: OrderItem[]
    goodsCount: number
    goodsTotal: number
    deliveryFee: number
    packageFee: number
    discount: number
    couponDiscount: number
    integralDiscount: number
    totalAmount: number
    availableCoupons: any[]
    availableIntegral: number
  }>('/order/preview', params)
}

export const applyRefund = (orderId: number, params: {
  type: 'refund' | 'return'
  reason: string
  description: string
  images: string[]
}) => {
  return post(`/order/${orderId}/refund`, params)
}

export const getRefundDetail = (orderId: number) => {
  return get(`/order/${orderId}/refund`)
}

export const getOrderStatistics = (startDate: string, endDate: string) => {
  return get<{
    totalOrders: number
    totalAmount: number
    averageAmount: number
    completedOrders: number
    cancelledOrders: number
  }>('/order/statistics', { startDate, endDate })
}
