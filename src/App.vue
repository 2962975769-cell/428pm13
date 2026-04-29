<script setup lang="ts">
import { onLaunch, onShow, onHide } from '@dcloudio/uni-app'
import { useUserStore } from '@/store/modules/user'
import { useCartStore } from '@/store/modules/cart'

onLaunch(() => {
  console.log('App Launch')
  initApp()
})

onShow(() => {
  console.log('App Show')
})

onHide(() => {
  console.log('App Hide')
})

const initApp = () => {
  const userStore = useUserStore()
  const cartStore = useCartStore()
  
  userStore.initFromStorage()
  cartStore.initFromStorage()
  
  updateTabBarBadge()
}

const updateTabBarBadge = () => {
  const cartStore = useCartStore()
  const count = cartStore.totalCount
  
  if (count > 0) {
    uni.setTabBarBadge({
      index: 2,
      text: count > 99 ? '99+' : String(count)
    })
  } else {
    uni.removeTabBarBadge({
      index: 2
    })
  }
}
</script>

<style lang="scss">
@import './styles/variable.scss';
@import './styles/mixin.scss';

page {
  background-color: $bg-page;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Helvetica Neue', Helvetica, Arial, sans-serif;
  font-size: 28rpx;
  color: $text-primary;
  box-sizing: border-box;
  -webkit-font-smoothing: antialiased;
}

view, text, image, button {
  box-sizing: border-box;
}

button {
  padding: 0;
  margin: 0;
  background: transparent;
  border: none;
  
  &::after {
    border: none;
  }
}

input, textarea {
  font-family: inherit;
  font-size: inherit;
}

image {
  display: block;
}

.flex {
  display: flex;
}

.flex-center {
  display: flex;
  align-items: center;
  justify-content: center;
}

.flex-between {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.flex-column {
  display: flex;
  flex-direction: column;
}

.flex-1 {
  flex: 1;
}

.text-primary {
  color: $text-primary;
}

.text-secondary {
  color: $text-secondary;
}

.text-placeholder {
  color: $text-placeholder;
}

.text-price {
  color: $theme-color;
}

.bg-white {
  background-color: #fff;
}

.mt-10 {
  margin-top: 20rpx;
}

.mt-20 {
  margin-top: 40rpx;
}

.mb-10 {
  margin-bottom: 20rpx;
}

.mb-20 {
  margin-bottom: 40rpx;
}

.p-20 {
  padding: 40rpx;
}

.p-30 {
  padding: 60rpx;
}

.px-20 {
  padding-left: 40rpx;
  padding-right: 40rpx;
}

.py-20 {
  padding-top: 40rpx;
  padding-bottom: 40rpx;
}

.safe-area-bottom {
  padding-bottom: constant(safe-area-inset-bottom);
  padding-bottom: env(safe-area-inset-bottom);
}

.ellipsis-1 {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ellipsis-2 {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
