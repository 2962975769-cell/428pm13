<template>
  <view class="login-container">
    <view class="logo-section">
      <image class="logo" src="@/static/logo.png" mode="aspectFit" />
      <text class="app-name">零食小店</text>
      <text class="app-slogan">新鲜美味，快速送达</text>
    </view>

    <view class="login-form" v-if="loginType === 'phone'">
      <view class="form-item">
        <view class="form-label">手机号</view>
        <view class="form-input">
          <input 
            v-model="phone" 
            type="number" 
            placeholder="请输入手机号" 
            maxlength="11"
            @input="onPhoneInput"
          />
        </view>
      </view>

      <view class="form-item">
        <view class="form-label">验证码</view>
        <view class="form-input code-input">
          <input 
            v-model="code" 
            type="number" 
            placeholder="请输入验证码" 
            maxlength="6"
          />
          <button 
            class="code-btn" 
            :disabled="countdown > 0" 
            :class="{ 'disabled': countdown > 0 }"
            @click="sendCode"
          >
            {{ countdown > 0 ? `${countdown}s` : '获取验证码' }}
          </button>
        </view>
      </view>

      <button class="login-btn" :disabled="!canLogin" @click="handlePhoneLogin">
        登录
      </button>

      <view class="agreement">
        <checkbox 
          :checked="agreed" 
          @click="agreed = !agreed"
          color="#FF6B35"
        />
        <text class="agreement-text">
          我已阅读并同意
          <text class="link" @click="showAgreement('user')">《用户协议》</text>
          和
          <text class="link" @click="showAgreement('privacy')">《隐私政策》</text>
        </text>
      </view>
    </view>

    <view class="wx-login-section" v-else>
      <button class="wx-login-btn" open-type="getPhoneNumber" @getphonenumber="onGetPhoneNumber">
        <image class="wx-icon" src="@/static/icons/wx-login.png" mode="aspectFit" />
        微信一键登录
      </button>

      <view class="divider">
        <text class="divider-text">其他登录方式</text>
      </view>

      <button class="phone-login-btn" @click="switchLoginType('phone')">
        手机号登录
      </button>

      <view class="agreement">
        <checkbox 
          :checked="agreed" 
          @click="agreed = !agreed"
          color="#FF6B35"
        />
        <text class="agreement-text">
          我已阅读并同意
          <text class="link" @click="showAgreement('user')">《用户协议》</text>
          和
          <text class="link" @click="showAgreement('privacy')">《隐私政策》</text>
        </text>
      </view>
    </view>

    <view class="merchant-entry" @click="goToMerchantLogin">
      <text class="merchant-text">商家登录入口</text>
      <text class="arrow">›</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onLoad } from '@dcloudio/uni-app'
import { useUserStore } from '@/store/modules/user'
import { sendSmsCode, phoneLogin, wxLogin, getWxPhoneNumber } from '@/api/user'
import { isPhone, isSmsCode } from '@/utils/validate'
import { showToast, navigateTo, switchTab } from '@/utils/index'

const userStore = useUserStore()

const loginType = ref<'weixin' | 'phone'>('weixin')
const phone = ref('')
const code = ref('')
const countdown = ref(0)
const agreed = ref(false)
const loading = ref(false)

const canLogin = computed(() => {
  return isPhone(phone.value) && isSmsCode(code.value) && agreed.value && !loading.value
})

let countdownTimer: ReturnType<typeof setInterval> | null = null

onLoad((options) => {
  if (options.type === 'phone') {
    loginType.value = 'phone'
  }
})

const switchLoginType = (type: 'weixin' | 'phone') => {
  loginType.value = type
}

const onPhoneInput = (e: any) => {
  const value = e.detail.value
  if (value.length === 11 && countdown.value === 0) {
    if (!isPhone(value)) {
      showToast('请输入正确的手机号', 'error')
    }
  }
}

const sendCode = async () => {
  if (!isPhone(phone.value)) {
    showToast('请输入正确的手机号', 'error')
    return
  }
  
  if (!agreed.value) {
    showToast('请先同意用户协议', 'error')
    return
  }

  try {
    await sendSmsCode(phone.value, 'login')
    showToast('验证码已发送', 'success')
    startCountdown()
  } catch (error) {
    console.error('发送验证码失败:', error)
  }
}

const startCountdown = () => {
  countdown.value = 60
  if (countdownTimer) {
    clearInterval(countdownTimer)
  }
  countdownTimer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0) {
      if (countdownTimer) {
        clearInterval(countdownTimer)
        countdownTimer = null
      }
    }
  }, 1000)
}

const handlePhoneLogin = async () => {
  if (!canLogin.value) return

  loading.value = true
  try {
    await userStore.login('phone', {
      phone: phone.value,
      code: code.value
    })
    showToast('登录成功', 'success')
    
    setTimeout(() => {
      switchTab('/pages/index/index')
    }, 1500)
  } catch (error) {
    console.error('登录失败:', error)
  } finally {
    loading.value = false
  }
}

const onGetPhoneNumber = async (e: any) => {
  if (!agreed.value) {
    showToast('请先同意用户协议', 'error')
    return
  }

  const { code: phoneCode } = e.detail
  if (!phoneCode) {
    showToast('获取手机号失败', 'error')
    return
  }

  loading.value = true
  try {
    const loginRes = await uni.login({
      provider: 'weixin'
    })

    if (loginRes.code) {
      const result = await userStore.login('weixin')
      
      if (result.isNewUser) {
        try {
          const phoneResult = await getWxPhoneNumber(phoneCode)
          if (phoneResult.phone) {
            loginType.value = 'phone'
            phone.value = phoneResult.phone
          }
        } catch (error) {
          console.error('获取微信手机号失败:', error)
          loginType.value = 'phone'
        }
      } else {
        showToast('登录成功', 'success')
        setTimeout(() => {
          switchTab('/pages/index/index')
        }, 1500)
      }
    }
  } catch (error) {
    console.error('微信登录失败:', error)
  } finally {
    loading.value = false
  }
}

const showAgreement = (type: 'user' | 'privacy') => {
  navigateTo(`/pages/agreement/agreement?type=${type}`)
}

const goToMerchantLogin = () => {
  navigateTo('/pages_merchant/login/login')
}
</script>

<style lang="scss" scoped>
.login-container {
  min-height: 100vh;
  background: linear-gradient(180deg, #FFF5F0 0%, #FFFFFF 100%);
  padding: 80rpx 60rpx;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.logo-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 100rpx;

  .logo {
    width: 160rpx;
    height: 160rpx;
    margin-bottom: 32rpx;
  }

  .app-name {
    font-size: 48rpx;
    font-weight: 600;
    color: #333;
    margin-bottom: 12rpx;
  }

  .app-slogan {
    font-size: 28rpx;
    color: #999;
  }
}

.login-form {
  .form-item {
    margin-bottom: 40rpx;
  }

  .form-label {
    font-size: 28rpx;
    color: #666;
    margin-bottom: 16rpx;
  }

  .form-input {
    background: #fff;
    border-radius: 16rpx;
    padding: 0 32rpx;
    height: 96rpx;
    display: flex;
    align-items: center;
    border: 2rpx solid #E5E5E5;

    &.code-input {
      padding-right: 0;
      display: flex;
      justify-content: space-between;

      input {
        flex: 1;
      }
    }

    input {
      flex: 1;
      height: 100%;
      font-size: 32rpx;
      color: #333;
    }

    .code-btn {
      width: 220rpx;
      height: 100%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 28rpx;
      color: #FF6B35;
      background: #FFF5F0;
      border-radius: 0 14rpx 14rpx 0;
      margin: 0;
      padding: 0;
      line-height: 1;

      &.disabled {
        color: #999;
        background: #F5F5F5;
      }
    }
  }

  .login-btn {
    width: 100%;
    height: 96rpx;
    background: linear-gradient(135deg, #FF6B35 0%, #FF8C5A 100%);
    border-radius: 48rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32rpx;
    font-weight: 500;
    color: #fff;
    margin-top: 60rpx;
    box-shadow: 0 8rpx 24rpx rgba(255, 107, 53, 0.3);

    &::after {
      border: none;
    }
  }
}

.wx-login-section {
  .wx-login-btn {
    width: 100%;
    height: 96rpx;
    background: #07C160;
    border-radius: 48rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32rpx;
    color: #fff;
    box-shadow: 0 8rpx 24rpx rgba(7, 193, 96, 0.25);

    &::after {
      border: none;
    }

    .wx-icon {
      width: 40rpx;
      height: 40rpx;
      margin-right: 16rpx;
    }
  }

  .divider {
    display: flex;
    align-items: center;
    margin: 60rpx 0;

    &::before,
    &::after {
      content: '';
      flex: 1;
      height: 1rpx;
      background: #E5E5E5;
    }

    .divider-text {
      padding: 0 32rpx;
      font-size: 26rpx;
      color: #999;
    }
  }

  .phone-login-btn {
    width: 100%;
    height: 96rpx;
    background: #fff;
    border: 2rpx solid #FF6B35;
    border-radius: 48rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32rpx;
    color: #FF6B35;

    &::after {
      border: none;
    }
  }
}

.agreement {
  display: flex;
  align-items: flex-start;
  margin-top: 48rpx;

  checkbox {
    margin-right: 16rpx;
    margin-top: 4rpx;
    transform: scale(0.8);
  }

  .agreement-text {
    flex: 1;
    font-size: 24rpx;
    color: #999;
    line-height: 1.6;

    .link {
      color: #FF6B35;
    }
  }
}

.merchant-entry {
  display: flex;
  align-items: center;
  justify-content: center;
  margin-top: auto;
  padding-top: 40rpx;

  .merchant-text {
    font-size: 26rpx;
    color: #999;
  }

  .arrow {
    font-size: 26rpx;
    color: #999;
    margin-left: 4rpx;
  }
}
</style>
