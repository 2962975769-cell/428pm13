import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getOrderList, getOrderDetail, createOrder, cancelOrder, payOrder, confirmReceive, deleteOrder, getOrderStatusCount } from '@/api/order'

export type OrderStatus = 'pending_payment' | 'pending_shipment' | 'shipped' | 'completed' | 'cancelled' | 'refunded'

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
  address: {
    id: number
    name: string
    phone: string
    province: string
    city: string
    district: string
    detail: string
  }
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
  tracking: {
    id: number
    orderId: number
    status: string
    statusText: string
    description: string
    operator: string
    createTime: string
  }[]
  canCancel: boolean
  canPay: boolean
  canReceive: boolean
  canReview: boolean
  canAftersale: boolean
}

export const useOrderStore = defineStore('order', () => {
  const orderList = ref<Order[]>([])
  const currentOrder = ref<Order | null>(null)
  const statusCount = ref({
    pendingPayment: 0,
    pendingShipment: 0,
    shipped: 0,
    completed: 0
  })
  const loading = ref(false)
  const total = ref(0)

  const pendingPaymentOrders = computed(() => orderList.value.filter(o => o.status === 'pending_payment'))
  const pendingShipmentOrders = computed(() => orderList.value.filter(o => o.status === 'pending_shipment'))
  const shippedOrders = computed(() => orderList.value.filter(o => o.status === 'shipped'))
  const completedOrders = computed(() => orderList.value.filter(o => o.status === 'completed'))

  const fetchOrderList = async (status?: OrderStatus, page = 1, pageSize = 10) => {
    loading.value = true
    try {
      const result = await getOrderList({
        status,
        page,
        pageSize
      })
      if (page === 1) {
        orderList.value = result.list
      } else {
        orderList.value = [...orderList.value, ...result.list]
      }
      total.value = result.total
    } catch (error) {
      console.error('获取订单列表失败:', error)
    } finally {
      loading.value = false
    }
  }

  const fetchOrderDetail = async (orderId: number) => {
    try {
      const order = await getOrderDetail(orderId)
      currentOrder.value = order
      return order
    } catch (error) {
      console.error('获取订单详情失败:', error)
      throw error
    }
  }

  const createNewOrder = async (params: {
    cartIds: number[]
    addressId?: number
    deliveryType: 'self_pickup' | 'delivery'
    storeId?: number
    couponId?: number
    useIntegral: boolean
    integralAmount?: number
    remark?: string
  }) => {
    try {
      const result = await createOrder(params)
      return result
    } catch (error) {
      console.error('创建订单失败:', error)
      throw error
    }
  }

  const cancel = async (orderId: number, reason: string) => {
    try {
      await cancelOrder(orderId, reason)
      const index = orderList.value.findIndex(o => o.id === orderId)
      if (index > -1) {
        orderList.value[index].status = 'cancelled'
        orderList.value[index].statusText = '已取消'
        orderList.value[index].canCancel = false
      }
      if (currentOrder.value?.id === orderId) {
        currentOrder.value.status = 'cancelled'
        currentOrder.value.statusText = '已取消'
        currentOrder.value.canCancel = false
      }
    } catch (error) {
      console.error('取消订单失败:', error)
      throw error
    }
  }

  const pay = async (params: {
    orderId: number
    payMethod: 'wechat' | 'alipay' | 'balance'
    payAmount: number
  }) => {
    try {
      const result = await payOrder(params)
      if (result.success) {
        const index = orderList.value.findIndex(o => o.id === params.orderId)
        if (index > -1) {
          orderList.value[index].status = 'pending_shipment'
          orderList.value[index].statusText = '待发货'
          orderList.value[index].canPay = false
        }
        if (currentOrder.value?.id === params.orderId) {
          currentOrder.value.status = 'pending_shipment'
          currentOrder.value.statusText = '待发货'
          currentOrder.value.canPay = false
        }
      }
      return result
    } catch (error) {
      console.error('支付订单失败:', error)
      throw error
    }
  }

  const confirmReceiveOrder = async (orderId: number) => {
    try {
      await confirmReceive(orderId)
      const index = orderList.value.findIndex(o => o.id === orderId)
      if (index > -1) {
        orderList.value[index].status = 'completed'
        orderList.value[index].statusText = '已完成'
        orderList.value[index].canReceive = false
        orderList.value[index].canReview = true
      }
      if (currentOrder.value?.id === orderId) {
        currentOrder.value.status = 'completed'
        currentOrder.value.statusText = '已完成'
        currentOrder.value.canReceive = false
        currentOrder.value.canReview = true
      }
    } catch (error) {
      console.error('确认收货失败:', error)
      throw error
    }
  }

  const deleteOrder = async (orderId: number) => {
    try {
      await deleteOrder(orderId)
      const index = orderList.value.findIndex(o => o.id === orderId)
      if (index > -1) {
        orderList.value.splice(index, 1)
      }
      if (currentOrder.value?.id === orderId) {
        currentOrder.value = null
      }
    } catch (error) {
      console.error('删除订单失败:', error)
      throw error
    }
  }

  const fetchStatusCount = async () => {
    try {
      const result = await getOrderStatusCount()
      statusCount.value = result
    } catch (error) {
      console.error('获取订单状态数量失败:', error)
    }
  }

  const clearCurrentOrder = () => {
    currentOrder.value = null
  }

  const clearOrderList = () => {
    orderList.value = []
    total.value = 0
  }

  return {
    orderList,
    currentOrder,
    statusCount,
    loading,
    total,
    pendingPaymentOrders,
    pendingShipmentOrders,
    shippedOrders,
    completedOrders,
    fetchOrderList,
    fetchOrderDetail,
    createNewOrder,
    cancel,
    pay,
    confirmReceiveOrder,
    deleteOrder,
    fetchStatusCount,
    clearCurrentOrder,
    clearOrderList
  }
})
