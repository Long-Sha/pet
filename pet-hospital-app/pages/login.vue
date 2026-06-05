<template>
	<view class="login-container">
		<view class="login-header">
			<view class="title">登录</view>
			<view class="subtitle">这里是丫丫宠物医院</view>
		</view>

		<view class="login-form">
			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-user input-icon"></view>
					<input
						v-model="loginForm.username"
						class="input"
						type="text"
						placeholder="请输入账号"
						maxlength="30"
					/>
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-password input-icon"></view>
					<input
						v-model="loginForm.password"
						type="password"
						class="input"
						placeholder="请输入密码"
						maxlength="20"
					/>
				</view>
			</view>

			<view class="form-item" v-if="captchaEnabled">
				<view class="captcha-wrapper">
					<view class="input-wrapper captcha-input">
						<view class="iconfont icon-code input-icon"></view>
						<input
							v-model="loginForm.code"
							type="number"
							class="input"
							placeholder="请输入验证码"
							maxlength="4"
						/>
					</view>
					<view class="captcha-code" @click="getCode">
						<image :src="codeUrl" class="captcha-img" mode="aspectFit"></image>
					</view>
				</view>
			</view>

			<view class="form-item">
				<button @click="handleLogin" class="login-btn">登录</button>
			</view>
		</view>

		<view class="login-footer">
			<view class="register-link" v-if="register">
				<text class="text">没有账号？</text>
				<text @click="handleUserRegister" class="link">立即注册</text>
			</view>
			<view class="forgot-link">
				<text @click="handleForgotPassword" class="link">忘记密码？</text>
			</view>
		</view>
	</view>
</template>

<script setup>
	import {
		ref,
		getCurrentInstance,
	} from 'vue'
	import {
		onLoad
	} from '@dcloudio/uni-app'
	import {
		getCodeImg, getInfo
	} from '@/api/login'
	import {
		getToken
	} from '@/utils/auth';

	import useUserStore from '@/store/modules/user'

	const userStore = useUserStore();

	const {
		proxy
	} = getCurrentInstance();

	const codeUrl = ref('');
	const captchaEnabled = ref(true);
	const register = ref(true);
	const loginForm = ref({
		username: "",
		password: "",
		code: "",
		uuid: ''
	});

	onLoad(() => {
		if (getToken() != '') {
			getInfo().then(res => {
				uni.reLaunch({url:'/pages/index'})
			}).catch(err => {
				userStore.logOut()
			})
		}
	})

	// 用户注册
	const handleForgotPassword = () => { proxy.$tab.redirectTo(`/pages/forgot-password/index`) }
		const handleUserRegister = () => {
		proxy.$tab.redirectTo(`/pages/register`)
	}
	// 获取图形验证码
	const getCode = () => {
		getCodeImg().then(res => {
			captchaEnabled.value = res.captchaEnabled === undefined ? true : res.captchaEnabled
			if (captchaEnabled.value) {
				codeUrl.value = 'data:image/gif;base64,' + res.img
				loginForm.value.uuid = res.uuid
			}
		})
	}
	// 登录方法
	const handleLogin = async () => {
		if (loginForm.value.username === "") {
			proxy.$modal.msgError("请输入您的账号")
		} else if (loginForm.value.password === "") {
			proxy.$modal.msgError("请输入您的密码")
		} else if (loginForm.value.code === "" && captchaEnabled.value) {
			proxy.$modal.msgError("请输入验证码")
		} else {
			proxy.$modal.loading("登录中，请耐心等待...")
			pwdLogin()
		}
	}
	// 密码登录
	const pwdLogin = async () => {
		userStore.login(loginForm.value).then(() => {
			proxy.$modal.closeLoading()
			loginSuccess()
		}).catch(() => {
			if (captchaEnabled.value) {
				getCode()
			}
		})
	}
	// 登录成功后，处理函数
	const loginSuccess = async (result) => {
		// 设置用户信息
		await userStore.getInfo().then(res => {
			uni.reLaunch({url:'/pages/index'})
		})
	}
	getCode();
</script>

<style lang="scss">
		page { background: #F0F4F0; }
		.login-container {
			min-height: 100vh;
			display: flex;
			flex-direction: column;
			justify-content: center;
			padding: 0 52rpx;

			.login-header {
				text-align: center;
				margin-bottom: 50rpx;

				.title { font-size: 44rpx; font-weight: 700; color: #2D3436; margin-bottom: 8rpx; }
				.subtitle { font-size: 26rpx; color: #636E72; }
			}

			.login-form {
				background: #fff;
				border-radius: 24rpx;
				padding: 40rpx 36rpx;
				box-shadow: 0 2rpx 16rpx rgba(0,0,0,0.05);

				.form-item {
					margin-bottom: 24rpx;

					.input-wrapper {
						display: flex;
						align-items: center;
						background: #F5F7F5;
						border-radius: 16rpx;
						padding: 20rpx 24rpx;

						.input-icon { font-size: 34rpx; color: #A0B0A4; margin-right: 16rpx; }
						.input { flex: 1; font-size: 28rpx; color: #2D3436; background: transparent; }
					}

					.captcha-wrapper {
						display: flex; align-items: center; gap: 16rpx;
						.captcha-input { flex: 1; }
						.captcha-code {
							width: 210rpx; height: 70rpx; border-radius: 14rpx;
							overflow: hidden; background: #F5F7F5;
							.captcha-img { width: 100%; height: 100%; }
						}
					}

					.login-btn {
						width: 100%; height: 92rpx; line-height: 92rpx;
						background: #5B9A6F; border-radius: 46rpx;
						color: #fff; font-size: 32rpx; font-weight: 600;
						border: none; margin-top: 8rpx;
						padding: 0; text-align: center;
						&::after { border: none; }
					}
				}
			}

			.login-footer {
				text-align: center; padding: 32rpx 0;

				.forgot-link {
					margin-bottom: 16rpx;
					.link { font-size: 26rpx; color: #5B9A6F; }
				}

				.register-link {
					.text { font-size: 26rpx; color: #636E72; }
					.link { font-size: 26rpx; color: #5B9A6F; font-weight: 600; margin-left: 10rpx; }
				}
			}
		}
	</style>
