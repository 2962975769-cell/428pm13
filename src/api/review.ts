import { get, post, put, del } from '@/utils/request'

export type ReviewRating = 1 | 2 | 3 | 4 | 5
export type ReviewType = 'all' | 'good' | 'medium' | 'bad' | 'hasImage' | 'hasVideo'

export interface Review {
  id: number
  orderId: number
  orderNo: string
  orderItemId: number
  goodsId: number
  goodsName: string
  goodsImage: string
  userId: number
  userName: string
  userAvatar: string
  rating: ReviewRating
  content: string
  images: string[]
  videos: string[]
  tags: string[]
  isAnonymous: boolean
  isTop: boolean
  isRecommend: boolean
  likeCount: number
  replyCount: number
  isLiked: boolean
  createTime: string
  updateTime: string
  merchantReply: {
    id: number
    content: string
    createTime: string
  } | null
  additionalReview: {
    id: number
    content: string
    images: string[]
    videos: string[]
    createTime: string
    daysAfter: number
  } | null
}

export interface PublishReviewParams {
  orderId: number
  orderItemId: number
  goodsId: number
  rating: ReviewRating
  content: string
  images: string[]
  videos: string[]
  tags: string[]
  isAnonymous: boolean
}

export const publishReview = (params: PublishReviewParams) => {
  return post<{
    reviewId: number
  }>('/review/publish', params)
}

export const getGoodsReviews = (goodsId: number, type?: ReviewType, page?: number, pageSize?: number) => {
  return get<{
    list: Review[]
    total: number
    statistics: {
      totalCount: number
      goodCount: number
      mediumCount: number
      badCount: number
      hasImageCount: number
      hasVideoCount: number
      averageRating: number
      tags: {
        name: string
        count: number
      }[]
    }
  }>(`/review/goods/${goodsId}`, {
    type,
    page,
    pageSize
  })
}

export const getMyReviews = (page?: number, pageSize?: number) => {
  return get<{
    list: Review[]
    total: number
  }>('/review/my', {
    page,
    pageSize
  })
}

export const getReviewDetail = (id: number) => {
  return get<Review>(`/review/${id}`)
}

export const updateReview = (id: number, params: Partial<PublishReviewParams>) => {
  return put(`/review/${id}`, params)
}

export const deleteReview = (id: number) => {
  return del(`/review/${id}`)
}

export const likeReview = (id: number) => {
  return post<{
    isLiked: boolean
    likeCount: number
  }>(`/review/${id}/like`)
}

export const publishAdditionalReview = (reviewId: number, params: {
  content: string
  images: string[]
  videos: string[]
}) => {
  return post(`/review/${reviewId}/additional`, params)
}

export const getPendingReviews = () => {
  return get<{
    list: {
      orderId: number
      orderNo: string
      orderItemId: number
      goodsId: number
      goodsName: string
      goodsImage: string
      price: number
      quantity: number
      canReview: boolean
      daysRemaining: number
    }[]
    total: number
  }>('/review/pending')
}

export const checkCanReview = (orderItemId: number) => {
  return get<{
    canReview: boolean
    reason: string
    daysRemaining: number
  }>('/review/check-can', {
    orderItemId
  })
}

export const getReviewTags = (goodsId: number) => {
  return get<{
    tags: {
      id: number
      name: string
      type: 'positive' | 'negative' | 'neutral'
    }[]
  }>(`/review/tags`, {
    goodsId
  })
}

export const getStoreReviews = (storeId: number, type?: ReviewType, page?: number, pageSize?: number) => {
  return get<{
    list: Review[]
    total: number
    statistics: {
      totalCount: number
      averageRating: number
      serviceRating: number
      deliveryRating: number
      goodsRating: number
    }
  }>(`/review/store/${storeId}`, {
    type,
    page,
    pageSize
  })
}

export const getReviewStatistics = (goodsId?: number, storeId?: number) => {
  return get<{
    totalCount: number
    goodCount: number
    mediumCount: number
    badCount: number
    averageRating: number
    goodRate: string
    tags: {
      name: string
      count: number
      type: 'positive' | 'negative'
    }[]
  }>('/review/statistics', {
    goodsId,
    storeId
  })
}
