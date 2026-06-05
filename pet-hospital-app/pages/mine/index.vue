<template>
	<view class="mine-container">
		<!--顶部个人信息栏-->
		<view class="header-section">
			<view class="user-profile">
				<view class="avatar-container">
					<view v-if="!userStore.avatar" class="cu-avatar xl round bg-white">
						<view class="iconfont icon-people text-gray icon"></view>
					</view>
					<image v-if="userStore.avatar" @click="handleToAvatar" :src="userStore.avatar" class="cu-avatar xl round"
						mode="widthFix">
					</image>
				</view>
				<view class="user-info-container">
					<view v-if="!userStore.name" @click="handleToLogin" class="login-tip">
						点击登录
					</view>
					<view v-if="userStore.name" @click="handleToInfo" class="user-name">
						{{ userStore.name }}
					</view>
				</view>
				<view @click="handleToInfo" class="edit-profile-btn">
					<text>个人信息</text>
					<view class="iconfont icon-right"></view>
				</view>
			</view>
		</view>

		<view class="content-section">
			<!-- 功能菜单 -->
			<view class="menu-grid">
				<view class="menu-item" @click="handleToEditInfo">
					<view class="icon-container bg-blue">
						<view class="iconfont icon-user icon"></view>
					</view>
					<text class="menu-text">编辑资料</text>
				</view>
				<view class="menu-item" @click="handleToSetting">
					<view class="icon-container bg-green">
						<view class="iconfont icon-setting icon"></view>
					</view>
					<text class="menu-text">应用设置</text>
				</view>
			</view>
		</view>
	</view>
</template>

<script setup>
	import storage from '@/utils/storage'
	import {
		ref,
		getCurrentInstance,
	} from 'vue'

	import useUserStore from '@/store/modules/user'

	const userStore = useUserStore();

	const {
		proxy
	} = getCurrentInstance();

	const version = ref(getApp().globalData.config.appInfo.version);

	const handleToInfo = () => {
		proxy.$tab.navigateTo('/pages/mine/info/index')
	}
	const handleToEditInfo = () => {
		proxy.$tab.navigateTo('/pages/mine/info/edit')
	}
	const handleToSetting = () => {
		proxy.$tab.navigateTo('/pages/mine/setting/index')
	}
	const handleToLogin = () => {
		proxy.$tab.reLaunch('/pages/login')
	}
	const handleToAvatar = () => {
		uni.$once('update', function (){
			userStore.getInfo()
		})
		proxy.$tab.navigateTo('/pages/mine/avatar/index')
	}

	userStore.getInfo()
</script>

<style lang="scss">
	page {
		background-color: #f5f6fa;
	}

	.mine-container {
		width: 100%;
		

		.header-section {
			padding: 60rpx 40rpx;
			background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
			border-bottom-left-radius: 40rpx;
			border-bottom-right-radius: 40rpx;
			box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.1);

			.user-profile {
				display: flex;
				align-items: center;

				.avatar-container {
					.cu-avatar {
						width: 140rpx;
						height: 140rpx;
						border-radius: 50%;
						border: 6rpx solid rgba(255, 255, 255, 0.3);
						box-shadow: 0 8rpx 16rpx rgba(0, 0, 0, 0.1);

						.icon {
							font-size: 60rpx;
						}
					}
				}

				.user-info-container {
					flex: 1;
					margin-left: 30rpx;

					.login-tip {
						font-size: 36rpx;
						font-weight: 500;
						color: #fff;
					}

					.user-name {
						font-size: 40rpx;
						font-weight: 600;
						color: #fff;
					}
				}

				.edit-profile-btn {
					display: flex;
					align-items: center;
					background: rgba(255, 255, 255, 0.2);
					padding: 16rpx 30rpx;
					border-radius: 40rpx;
					font-size: 26rpx;
					color: #fff;

					.icon-right {
						margin-left: 10rpx;
						font-size: 24rpx;
					}
				}
			}
		}

		.content-section {
			padding: 0 30rpx;
			margin-top: -30rpx;
			position: relative;
			z-index: 10;

			.menu-grid {
				display: flex;
				flex-wrap: wrap;
				background: #fff;
				border-radius: 30rpx;
				padding: 40rpx 0;
				box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.05);

				.menu-item {
					flex: 0 0 50%;
					text-align: center;
					padding: 20rpx 0;
					display: flex;
					flex-direction: column;
					align-items: center;

					.icon-container {
						width: 90rpx;
						height: 90rpx;
						border-radius: 50%;
						display: flex;
						align-items: center;
						justify-content: center;
						margin-bottom: 16rpx;
						color: #fff;
						box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.1);

						.icon {
							font-size: 40rpx;
						}
					}

					.bg-blue { background-color: #409EFF; }
					.bg-green { background-color: #67C23A; }

					.menu-text {
						font-size: 28rpx;
						color: #333;
						font-weight: 500;
					}
				}
			}
		}
	}
</style>