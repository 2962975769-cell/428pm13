import { get, post, put } from '@/utils/request'

export type AftersaleType = 'refund' | 'return' | 'exchange'
export type AftersaleStatus = 'pending' | 'processing' | 'approved' | 'rejected' | 'completed' | 'cancelled'

export interface AftersaleItem {
  id: number
  aftersaleId: number
  orderItemId: number
  goodsId: number
  goodsName: string
  goodsImage: string
  skuId: number
  skuName: string
  skuSpecs: string
  price: number
  quantity: number
  totalPrice: number
  refundPrice: number
}

export interface Aftersale {
  id: number
  aftersaleNo: string
  orderId: number
  orderNo: string
  userId: number
  type: AftersaleType
  typeText: string
  status: AftersaleStatus
  statusText: string
  reason: string
  description: string
  images: string[]
  videos: string[]
  refundAmount: number
  refundMethod: string
  refundTime: string
  applyTime: string
  processTime: string
  completeTime: string
  operator: string
  rejectReason: string
  items: AftersaleItem[]
  tracking: AftersaleTracking[]
  canCancel: boolean
  canModify: boolean
  canSubmit: boolean
}

export interface AftersaleTracking {
  id: number
  aftersaleId: number
  status: string
  statusText: string
  description: string
  operator: string
  operatorRole: string
  images: string[]
  createTime: string
}

export interface ApplyAftersaleParams {
  orderId: number
  type: AftersaleType
  reason: string
  description: string
  images: string[]
  videos: string[]
  items: {
    orderItemId: number
    quantity: number
    refundPrice: number
  }[]
}

export const applyAftersale = (params: ApplyAftersaleParams) => {
  return post<{
    aftersaleId: number
    aftersaleNo: string
  }>('/aftersale/apply', params)
}

export const getAftersaleList = (status?: AftersaleStatus, page?: number, pageSize?: number) => {
  return get<{
    list: Aftersale[]
    total: number
  }>('/aftersale/list', {
    status,
    page,
    pageSize
  })
}

export const getAftersaleDetail = (id: number) => {
  return get<Aftersale>(`/aftersale/${id}`)
}

export const cancelAftersale = (id: number) => {
  return put(`/aftersale/${id}/cancel`)
}

export const modifyAftersale = (id: number, params: Partial<ApplyAftersaleParams>) => {
  return put(`/aftersale/${id}`, params)
}

export const submitAftersale = (id: number) => {
  return put(`/aftersale/${id}/submit`)
}

export const getAftersaleByOrderId = (orderId: number) => {
  return get<Aftersale | null>(`/aftersale/by-order`, {
    orderId
  })
}

export const getAftersaleReasons = (type: AftersaleType) => {
  return get<{
    type: AftersaleType
    reasons: {
      id: number
      name: string
      description: string
    }[]
  }>('/aftersale/reasons', {
    type
  })
}

export const getAftersaleStatusCount = () => {
  return get<{
    pending: number
    processing: number
    approved: number
    completed: number
    total: number
  }>('/aftersale/status-count')
}

export const uploadAftersaleEvidence = (aftersaleId: number, files: { type: 'image' | 'video'; url: string }[]) => {
  return post(`/aftersale/${aftersaleId}/evidence`, {
    files
  })
}

export const getAftersaleTracking = (id: number) => {
  return get<AftersaleTracking[]>(`/aftersale/${id}/tracking`)
}

export const contactMerchant = (aftersaleId: number, message: string) => {
  return post(`/aftersale/${aftersaleId}/contact`, {
    message
  })
}

export const checkCanAftersale = (orderId: number) => {
  return get<{
    canAftersale: boolean
    reason: string
    availableTypes: AftersaleType[]
  }>('/aftersale/check-can', {
    orderId
  })
}

export const getAftersaleStatistics = () => {
  return get<{
    totalCount: number
    pendingCount: number
    processingCount: number
    completedCount: number
    totalRefundAmount: number
    averageProcessTime: string
  }>('/aftersale/statistics')
}
