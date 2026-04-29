import { get, post } from '@/utils/request'

export type ActivityType = 'seckill' | 'group' | 'discount' | 'flash_sale'
export type ActivityStatus = 'pending' | 'active' | 'ended'
export type GroupStatus = 'pending' | 'progressing' | 'success' | 'failed'

export interface SeckillActivity {
  id: number
  name: string
  type: 'seckill'
  goodsId: number
  goodsName: string
  goodsImage: string
  skuId: number
  skuName: string
  originalPrice: number
  seckillPrice: number
  totalStock: number
  sellStock: number
  remainStock: number
  limitQuantity: number
  perLimit: number
  startTime: string
  endTime: string
  status: ActivityStatus
  isStart: boolean
  isEnd: boolean
  countdown: number
}

export interface GroupActivity {
  id: number
  name: string
  type: 'group'
  goodsId: number
  goodsName: string
  goodsImage: string
  skuId: number
  skuName: string
  originalPrice: number
  groupPrice: number
  groupCount: number
  currentCount: number
  totalStock: number
  sellStock: number
  remainStock: number
  perLimit: number
  startTime: string
  endTime: string
  validHours: number
  status: ActivityStatus
  groups: GroupItem[]
}

export interface GroupItem {
  id: number
  activityId: number
  groupNo: string
  leaderId: number
  leaderName: string
  leaderAvatar: string
  currentCount: number
  needCount: number
  expireTime: string
  status: GroupStatus
  members: GroupMember[]
}

export interface GroupMember {
  id: number
  groupId: number
  userId: number
  userName: string
  userAvatar: string
  isLeader: boolean
  joinTime: string
}

export interface DiscountActivity {
  id: number
  name: string
  type: 'discount'
  discount: number
  minAmount: number
  maxAmount: number
  startTime: string
  endTime: string
  status: ActivityStatus
  scope: 'all' | 'category' | 'goods'
  scopeIds: number[]
}

export interface ActivityBanner {
  id: number
  title: string
  image: string
  link: string
  type: 'activity' | 'goods' | 'page'
  targetId: number
  sort: number
  startTime: string
  endTime: string
}

export const getSeckillList = (status?: ActivityStatus, page?: number, pageSize?: number) => {
  return get<{
    list: SeckillActivity[]
    total: number
  }>('/activity/seckill/list', {
    status,
    page,
    pageSize
  })
}

export const getCurrentSeckill = () => {
  return get<{
    current: SeckillActivity[]
    next: SeckillActivity[]
    countdown: number
  }>('/activity/seckill/current')
}

export const getSeckillDetail = (id: number) => {
  return get<SeckillActivity>(`/activity/seckill/${id}`)
}

export const getGroupList = (status?: ActivityStatus, page?: number, pageSize?: number) => {
  return get<{
    list: GroupActivity[]
    total: number
  }>('/activity/group/list', {
    status,
    page,
    pageSize
  })
}

export const getGroupDetail = (id: number) => {
  return get<GroupActivity>(`/activity/group/${id}`)
}

export const getGroupItemDetail = (groupId: number) => {
  return get<GroupItem>(`/activity/group/item/${groupId}`)
}

export const createGroup = (activityId: number) => {
  return post<{
    groupId: number
    groupNo: string
    orderId: number
  }>('/activity/group/create', {
    activityId
  })
}

export const joinGroup = (groupId: number) => {
  return post<{
    success: boolean
    orderId: number
  }>('/activity/group/join', {
    groupId
  })
}

export const getMyGroups = (status?: GroupStatus, page?: number, pageSize?: number) => {
  return get<{
    list: GroupItem[]
    total: number
  }>('/activity/group/my', {
    status,
    page,
    pageSize
  })
}

export const getActivityBanners = (position?: string) => {
  return get<ActivityBanner[]>('/activity/banners', {
    position
  })
}

export const getHomeActivities = () => {
  return get<{
    banners: ActivityBanner[]
    seckill: SeckillActivity[]
    group: GroupActivity[]
    discount: DiscountActivity[]
  }>('/activity/home')
}

export const getActivityGoodsList = (activityType: ActivityType, page: number, pageSize: number) => {
  return get<{
    list: any[]
    total: number
  }>('/activity/goods-list', {
    type: activityType,
    page,
    pageSize
  })
}

export const checkActivityStatus = (activityType: ActivityType, activityId: number) => {
  return get<{
    status: ActivityStatus
    isStart: boolean
    isEnd: boolean
    countdown: number
    remainStock: number
  }>('/activity/check-status', {
    type: activityType,
    id: activityId
  })
}

export const getActivityRules = (activityType: ActivityType) => {
  return get<{
    type: ActivityType
    rules: {
      title: string
      content: string
    }[]
  }>('/activity/rules', {
    type: activityType
  })
}

export const shareActivity = (activityType: ActivityType, activityId: number) => {
  return get<{
    title: string
    image: string
    path: string
    qrcode: string
  }>('/activity/share', {
    type: activityType,
    id: activityId
  })
}

export const getGroupShareInfo = (groupId: number) => {
  return get<{
    groupId: number
    groupNo: string
    title: string
    image: string
    path: string
    qrcode: string
    leaderName: string
    leaderAvatar: string
    currentCount: number
    needCount: number
    expireTime: string
  }>(`/activity/group/share/${groupId}`)
}
