<template>
	<view class="container">
		<view class="setting-header">
			<view class="header-content">
				<view class="icon-container">
					<view class="iconfont icon-setting setting-icon"></view>
				</view>
				<text class="header-title">应用设置</text>
			</view>
		</view>

		<view class="content">
			<view class="menu-list">
				<view class="menu-item" @click="handleToPwd">
					<view class="item-content">
						<view class="iconfont icon-password menu-icon"></view>
						<text class="menu-text">修改密码</text>
					</view>
					<view class="iconfont icon-right arrow-icon"></view>
				</view>

				<view class="menu-item" @click="handleCleanTmp">
					<view class="item-content">
						<view class="iconfont icon-clean menu-icon"></view>
						<text class="menu-text">清理缓存</text>
					</view>
					<view class="iconfont icon-right arrow-icon"></view>
				</view>
			</view>

			<view class="logout-section">
				<button class="logout-btn" @click="handleLogout">退出登录</button>
			</view>
		</view>
	</view>
</template>

<script setup>
import {getCurrentInstance} from 'vue'
import useUserStore from '@/store/modules/user'

const userStore = useUserStore();
const {proxy} = getCurrentInstance();

const handleToPwd = () => {
    proxy.$tab.navigateTo('/pages/mine/pwd/index')
}

const handleCleanTmp = () => {
    proxy.$modal.confirm('确定清空缓存吗？登陆状态会失效。').then(res => {
        userStore.logOut().then(res => {
            uni.clearStorageSync()
            proxy.$tab.reLaunch('/pages/login')
        })
    })
}

const handleLogout = () => {
    proxy.$modal.confirm('确定注销并退出系统吗？').then(res => {
        userStore.logOut().then(res => {
            proxy.$tab.reLaunch('/pages/login')
        })
    })
}
</script>

<style lang="scss" scoped>
page {
    background-color: #f5f6fa;
}

.container {
    
    padding-bottom: 40rpx;
}

.setting-header {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    padding: 60rpx 40rpx;
    border-bottom-left-radius: 40rpx;
    border-bottom-right-radius: 40rpx;
    box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.1);

    .header-content {
        display: flex;
        flex-direction: column;
        align-items: center;

        .icon-container {
            width: 120rpx;
            height: 120rpx;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.2);
            display: flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 24rpx;
            border: 6rpx solid rgba(255, 255, 255, 0.3);

            .setting-icon {
                font-size: 56rpx;
                color: #fff;
            }
        }

        .header-title {
            color: #fff;
            font-size: 36rpx;
            font-weight: 500;
        }
    }
}

.content {
    padding: 30rpx;
    margin-top: -30rpx;
    position: relative;
    z-index: 10;
}

.menu-list {
    background: #fff;
    border-radius: 20rpx;
    box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.05);
    overflow: hidden;
    margin-bottom: 30rpx;
}

.menu-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 36rpx 30rpx;
    border-bottom: 2rpx solid #f5f5f5;

    &:last-child { border-bottom: none; }

    .item-content {
        display: flex;
        align-items: center;

        .menu-icon {
            font-size: 36rpx;
            color: #4facfe;
            margin-right: 24rpx;
            width: 48rpx;
            text-align: center;
        }

        .menu-text {
            font-size: 30rpx;
            color: #333;
        }
    }

    .arrow-icon {
        font-size: 28rpx;
        color: #ccc;
    }
}

.logout-section {
    padding: 0 10rpx;
}

.logout-btn {
    background: #fff;
    border: 2rpx solid #ff4d4f;
    color: #ff4d4f;
    font-size: 32rpx;
    font-weight: 500;
    border-radius: 20rpx;
    height: 88rpx;
    line-height: 88rpx;
    width: 100%;
}
</style>