export const isPhone = (phone: string): boolean => {
  const reg = /^1[3-9]\d{9}$/
  return reg.test(phone)
}

export const isEmail = (email: string): boolean => {
  const reg = /^[\w-]+(\.[\w-]+)*@[\w-]+(\.[\w-]+)+$/
  return reg.test(email)
}

export const isIdCard = (idCard: string): boolean => {
  const reg = /(^\d{15}$)|(^\d{18}$)|(^\d{17}(\d|X|x)$)/
  return reg.test(idCard)
}

export const isPassword = (password: string): boolean => {
  return password.length >= 6 && password.length <= 20
}

export const isSmsCode = (code: string): boolean => {
  const reg = /^\d{4,6}$/
  return reg.test(code)
}

export const isEmpty = (value: any): boolean => {
  if (value === null || value === undefined) {
    return true
  }
  if (typeof value === 'string') {
    return value.trim() === ''
  }
  if (Array.isArray(value)) {
    return value.length === 0
  }
  if (typeof value === 'object') {
    return Object.keys(value).length === 0
  }
  return false
}

export const isNotEmpty = (value: any): boolean => {
  return !isEmpty(value)
}

export const isNumber = (value: any): boolean => {
  return typeof value === 'number' && !isNaN(value)
}

export const isPositiveNumber = (value: any): boolean => {
  return isNumber(value) && value > 0
}

export const isNonNegativeNumber = (value: any): boolean => {
  return isNumber(value) && value >= 0
}

export const isInteger = (value: any): boolean => {
  return isNumber(value) && Number.isInteger(value)
}

export const isPositiveInteger = (value: any): boolean => {
  return isInteger(value) && value > 0
}

export const isNonNegativeInteger = (value: any): boolean => {
  return isInteger(value) && value >= 0
}

export const isUrl = (url: string): boolean => {
  const reg = /^(https?:\/\/)?([\da-z.-]+)\.([a-z.]{2,6})([\/\w .-]*)*\/?$/
  return reg.test(url)
}

export const isName = (name: string): boolean => {
  const reg = /^[\u4e00-\u9fa5]{2,10}$/
  return reg.test(name)
}

export const isZipCode = (zipCode: string): boolean => {
  const reg = /^\d{6}$/
  return reg.test(zipCode)
}

export const isBankCard = (bankCard: string): boolean => {
  const reg = /^\d{16,19}$/
  return reg.test(bankCard)
}

export const validateRequired = (value: any, message = '此项不能为空'): string | null => {
  return isEmpty(value) ? message : null
}

export const validatePhone = (value: string, message = '请输入正确的手机号'): string | null => {
  return isPhone(value) ? null : message
}

export const validateEmail = (value: string, message = '请输入正确的邮箱'): string | null => {
  return isEmail(value) ? null : message
}

export const validatePassword = (value: string, message = '密码长度为6-20位'): string | null => {
  return isPassword(value) ? null : message
}

export const validateSmsCode = (value: string, message = '请输入正确的验证码'): string | null => {
  return isSmsCode(value) ? null : message
}

export const validateMinLength = (value: string, min: number, message?: string): string | null => {
  return value.length >= min ? null : message || `最少输入${min}个字符`
}

export const validateMaxLength = (value: string, max: number, message?: string): string | null => {
  return value.length <= max ? null : message || `最多输入${max}个字符`
}

export const validateRange = (value: number, min: number, max: number, message?: string): string | null => {
  return value >= min && value <= max ? null : message || `请输入${min}-${max}之间的数值`
}

export interface ValidateRule {
  required?: boolean
  message?: string
  pattern?: RegExp
  min?: number
  max?: number
  type?: 'phone' | 'email' | 'password' | 'smsCode' | 'idCard'
  validator?: (value: any) => string | null | Promise<string | null>
}

export const validate = (value: any, rules: ValidateRule[]): string | null => {
  for (const rule of rules) {
    if (rule.required && isEmpty(value)) {
      return rule.message || '此项不能为空'
    }
    
    if (rule.type) {
      switch (rule.type) {
        case 'phone':
          if (!isPhone(value)) {
            return rule.message || '请输入正确的手机号'
          }
          break
        case 'email':
          if (!isEmail(value)) {
            return rule.message || '请输入正确的邮箱'
          }
          break
        case 'password':
          if (!isPassword(value)) {
            return rule.message || '密码长度为6-20位'
          }
          break
        case 'smsCode':
          if (!isSmsCode(value)) {
            return rule.message || '请输入正确的验证码'
          }
          break
        case 'idCard':
          if (!isIdCard(value)) {
            return rule.message || '请输入正确的身份证号'
          }
          break
      }
    }
    
    if (rule.pattern && !rule.pattern.test(value)) {
      return rule.message || '格式不正确'
    }
    
    if (rule.min !== undefined && value.length < rule.min) {
      return rule.message || `最少输入${rule.min}个字符`
    }
    
    if (rule.max !== undefined && value.length > rule.max) {
      return rule.message || `最多输入${rule.max}个字符`
    }
    
    if (rule.validator) {
      const result = rule.validator(value)
      if (result) {
        return result
      }
    }
  }
  
  return null
}
