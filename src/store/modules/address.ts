import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getAddressList, getAddressDetail, getDefaultAddress, createAddress, updateAddress, deleteAddress, setDefaultAddress } from '@/api/address'

export interface Address {
  id: number
  name: string
  phone: string
  province: string
  provinceCode: string
  city: string
  cityCode: string
  district: string
  districtCode: string
  detail: string
  fullAddress: string
  isDefault: boolean
  latitude: number
  longitude: number
  createTime: string
}

export const useAddressStore = defineStore('address', () => {
  const addressList = ref<Address[]>([])
  const currentAddress = ref<Address | null>(null)
  const defaultAddress = ref<Address | null>(null)
  const loading = ref(false)

  const hasAddress = computed(() => addressList.value.length > 0)
  const addressCount = computed(() => addressList.value.length)

  const fetchAddressList = async () => {
    loading.value = true
    try {
      const list = await getAddressList()
      addressList.value = list
      defaultAddress.value = list.find(a => a.isDefault) || null
    } catch (error) {
      console.error('获取地址列表失败:', error)
    } finally {
      loading.value = false
    }
  }

  const fetchAddressDetail = async (id: number) => {
    try {
      const address = await getAddressDetail(id)
      currentAddress.value = address
      return address
    } catch (error) {
      console.error('获取地址详情失败:', error)
      throw error
    }
  }

  const fetchDefaultAddress = async () => {
    try {
      const address = await getDefaultAddress()
      defaultAddress.value = address
      return address
    } catch (error) {
      console.error('获取默认地址失败:', error)
      return null
    }
  }

  const createNewAddress = async (params: {
    name: string
    phone: string
    province: string
    provinceCode: string
    city: string
    cityCode: string
    district: string
    districtCode: string
    detail: string
    isDefault: boolean
    latitude?: number
    longitude?: number
  }) => {
    try {
      const result = await createAddress(params)
      await fetchAddressList()
      return result
    } catch (error) {
      console.error('创建地址失败:', error)
      throw error
    }
  }

  const updateExistingAddress = async (id: number, params: Partial<{
    name: string
    phone: string
    province: string
    provinceCode: string
    city: string
    cityCode: string
    district: string
    districtCode: string
    detail: string
    isDefault: boolean
    latitude?: number
    longitude?: number
  }>) => {
    try {
      await updateAddress(id, params)
      await fetchAddressList()
    } catch (error) {
      console.error('更新地址失败:', error)
      throw error
    }
  }

  const removeAddress = async (id: number) => {
    try {
      await deleteAddress(id)
      const index = addressList.value.findIndex(a => a.id === id)
      if (index > -1) {
        addressList.value.splice(index, 1)
      }
      if (defaultAddress.value?.id === id) {
        defaultAddress.value = addressList.value.find(a => a.isDefault) || null
      }
    } catch (error) {
      console.error('删除地址失败:', error)
      throw error
    }
  }

  const setAsDefault = async (id: number) => {
    try {
      await setDefaultAddress(id)
      addressList.value.forEach(a => {
        a.isDefault = a.id === id
      })
      defaultAddress.value = addressList.value.find(a => a.isDefault) || null
    } catch (error) {
      console.error('设置默认地址失败:', error)
      throw error
    }
  }

  const selectAddress = (address: Address) => {
    currentAddress.value = address
  }

  const clearCurrentAddress = () => {
    currentAddress.value = null
  }

  const clearAddressList = () => {
    addressList.value = []
    defaultAddress.value = null
    currentAddress.value = null
  }

  return {
    addressList,
    currentAddress,
    defaultAddress,
    loading,
    hasAddress,
    addressCount,
    fetchAddressList,
    fetchAddressDetail,
    fetchDefaultAddress,
    createNewAddress,
    updateExistingAddress,
    removeAddress,
    setAsDefault,
    selectAddress,
    clearCurrentAddress,
    clearAddressList
  }
})
