import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getMemberInfo, getMemberLevelList, signIn, getSignInStatus, getIntegralLogList } from '@/api/member'

export interface MemberLevel {
  id: number
  name: string
  level: number
  minIntegral: number
  maxIntegral: number
  icon: string
  color: string
  privileges: {
    id: number
    name: string
    description: string
    icon: string
    type: 'discount' | 'free_shipping' | 'extra_integral' | 'birthday' | 'service'
  }[]
  discount: number
  freeShipping: boolean
  freeShippingAmount: number
  extraIntegral: number
  birthdayCoupon: boolean
}

export interface MemberInfo {
  id: number
  userId: number
  levelId: number
  levelName: string
  level: number
  integral: number
  totalIntegral: number
  nextLevelIntegral: number
  nextLevelName: string
  progress: number
  joinTime: string
  lastConsumeTime: string
  consumeCount: number
  consumeAmount: number
}

export const useMemberStore = defineStore('member', () => {
  const memberInfo = ref<MemberInfo | null>(null)
  const memberLevels = ref<MemberLevel[]>([])
  const signInStatus = ref<{
    todaySigned: boolean
    continuousDays: number
    totalDays: number
    thisMonthSignDays: number
    signRecords: {
      date: string
      signed: boolean
      integral: number
    }[]
  } | null>(null)
  const integralLogs = ref<{
    id: number
    userId: number
    type: 'income' | 'expense'
    amount: number
    balance: number
    source: string
    description: string
    createTime: string
  }[]>([])
  const loading = ref(false)

  const currentLevel = computed(() => {
    if (!memberInfo.value) return null
    return memberLevels.value.find(l => l.level === memberInfo.value?.level) || null
  })

  const nextLevel = computed(() => {
    if (!memberInfo.value) return null
    const currentIndex = memberLevels.value.findIndex(l => l.level === memberInfo.value?.level)
    if (currentIndex < memberLevels.value.length - 1) {
      return memberLevels.value[currentIndex + 1]
    }
    return null
  })

  const progressPercentage = computed(() => {
    if (!memberInfo.value || !nextLevel.value) return 100
    const current = memberInfo.value.totalIntegral
    const min = currentLevel?.minIntegral || 0
    const max = nextLevel.value.minIntegral
    return Math.min(100, Math.round(((current - min) / (max - min)) * 100))
  })

  const fetchMemberInfo = async () => {
    try {
      const info = await getMemberInfo()
      memberInfo.value = info
    } catch (error) {
      console.error('获取会员信息失败:', error)
    }
  }

  const fetchMemberLevels = async () => {
    try {
      const levels = await getMemberLevelList()
      memberLevels.value = levels
    } catch (error) {
      console.error('获取会员等级列表失败:', error)
    }
  }

  const doSignIn = async () => {
    try {
      const result = await signIn()
      if (result.signed) {
        await fetchSignInStatus()
        await fetchMemberInfo()
      }
      return result
    } catch (error) {
      console.error('签到失败:', error)
      throw error
    }
  }

  const fetchSignInStatus = async () => {
    try {
      const status = await getSignInStatus()
      signInStatus.value = status
    } catch (error) {
      console.error('获取签到状态失败:', error)
    }
  }

  const fetchIntegralLogs = async (type?: 'income' | 'expense', page = 1, pageSize = 10) => {
    loading.value = true
    try {
      const result = await getIntegralLogList(page, pageSize, type)
      if (page === 1) {
        integralLogs.value = result.list
      } else {
        integralLogs.value = [...integralLogs.value, ...result.list]
      }
    } catch (error) {
      console.error('获取积分日志失败:', error)
    } finally {
      loading.value = false
    }
  }

  const clearMemberData = () => {
    memberInfo.value = null
    memberLevels.value = []
    signInStatus.value = null
    integralLogs.value = []
  }

  return {
    memberInfo,
    memberLevels,
    signInStatus,
    integralLogs,
    loading,
    currentLevel,
    nextLevel,
    progressPercentage,
    fetchMemberInfo,
    fetchMemberLevels,
    doSignIn,
    fetchSignInStatus,
    fetchIntegralLogs,
    clearMemberData
  }
})
