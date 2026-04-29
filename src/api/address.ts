import { get, post, put, del } from '@/utils/request'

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

export interface CreateAddressParams {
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
}

export const getAddressList = () => {
  return get<Address[]>('/address/list')
}

export const getAddressDetail = (id: number) => {
  return get<Address>(`/address/${id}`)
}

export const getDefaultAddress = () => {
  return get<Address | null>('/address/default')
}

export const createAddress = (params: CreateAddressParams) => {
  return post<{ id: number }>('/address', params)
}

export const updateAddress = (id: number, params: Partial<CreateAddressParams>) => {
  return put(`/address/${id}`, params)
}

export const deleteAddress = (id: number) => {
  return del(`/address/${id}`)
}

export const setDefaultAddress = (id: number) => {
  return put(`/address/${id}/default`)
}

export const getRegionData = () => {
  return get<{
    province: { code: string; name: string }[]
    city: { code: string; name: string; provinceCode: string }[]
    district: { code: string; name: string; cityCode: string }[]
  }>('/address/region')
}

export const searchAddress = (keyword: string) => {
  return get<Address[]>('/address/search', { keyword })
}

export const getAddressByLocation = (latitude: number, longitude: number) => {
  return get<{
    name: string
    address: string
    province: string
    city: string
    district: string
    latitude: number
    longitude: number
  }>('/address/by-location', {
    latitude,
    longitude
  })
}

export const selectAddress = (id: number) => {
  return post('/address/select', { id })
}

export const getSelectedAddress = () => {
  return get<Address | null>('/address/selected')
}
