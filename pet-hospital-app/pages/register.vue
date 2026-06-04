<template>
	<view class="register-container">
		<view class="register-header">
			<view class="title">注册</view>
			<view class="subtitle">创建您的账户</view>
		</view>

		<view class="register-form">
			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-user input-icon"></view>
					<input v-model="registerForm.username" class="input" type="text" placeholder="请输入账号" maxlength="30" />
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-password input-icon"></view>
					<input v-model="registerForm.password" type="password" class="input" placeholder="请输入密码" maxlength="20" />
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-password input-icon"></view>
					<input v-model="registerForm.confirmPassword" type="password" class="input" placeholder="请再次输入密码" maxlength="20" />
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-email input-icon"></view>
					<input v-model="registerForm.email" class="input" type="text" placeholder="请输入邮箱" maxlength="50" />
				</view>
			</view>

			<view class="form-item">
				<view class="captcha-wrapper">
					<view class="input-wrapper captcha-input">
						<view class="iconfont icon-code input-icon"></view>
						<input v-model="registerForm.emailCode" type="number" class="input" placeholder="请输入邮箱验证码" maxlength="6" />
					</view>
					<view class="captcha-code send-code-btn" @click="sendEmailCode">
						<text v-if="!counting">{{ countBtnText }}</text>
						<text v-else>{{ countdown }}s后重发</text>
					</view>
				</view>
			</view>

			<view class="form-item" v-if="captchaEnabled">
				<view class="captcha-wrapper">
					<view class="input-wrapper captcha-input">
						<view class="iconfont icon-code input-icon"></view>
						<input v-model="registerForm.code" type="number" class="input" placeholder="请输入图形验证码" maxlength="4" />
					</view>
					<view class="captcha-code" @click="getCode">
						<image :src="codeUrl" class="captcha-img" mode="aspectFit"></image>
					</view>
				</view>
			</view>

			<view class="form-item">
				<button @click="handleRegister" class="register-btn">注册</button>
			</view>
		</view>

		<view class="register-footer">
			<view class="login-link">
				<text class="text">已有账号？</text>
				<text @click="handleUserLogin" class="link">立即登录</text>
			</view>
		</view>
	</view>
</template>

<script setup>
	import { ref, getCurrentInstance } from 'vue'
	import { getCodeImg, register as registerRequset, sendVerifyCode } from '@/api/login'

	const { proxy } = getCurrentInstance()

	const codeUrl = ref('')
	const captchaEnabled = ref(false)
	const registerForm = ref({
		username: "", password: "", confirmPassword: "",
		email: "", emailCode: "", code: "", uuid: ''
	})
	const counting = ref(false)
	const countdown = ref(60)
	const countBtnText = ref("发送验证码")
	let timer = null

	const handleUserLogin = () => { proxy.$tab.redirectTo('/pages/login') }

	const getCode = () => {
		getCodeImg().then(res => {
			captchaEnabled.value = res.captchaEnabled === undefined ? true : res.captchaEnabled
			if (captchaEnabled.value) {
				codeUrl.value = 'data:image/gif;base64,' + res.img
				registerForm.value.uuid = res.uuid
			}
		})
	}

	const sendEmailCode = () => {
		const email = registerForm.value.email
		if (!email) return proxy.$modal.msgError("请先输入邮箱")
		if (!/^[\w.\-]+@[\w\-]+(\.[\w\-]+)+$/.test(email)) return proxy.$modal.msgError("邮箱格式不正确")
		if (counting.value) return
		counting.value = true; countdown.value = 60; countBtnText.value = "发送中..."
		sendVerifyCode(email).then(() => {
			proxy.$modal.msgSuccess("验证码已发送")
			timer = setInterval(() => { countdown.value--; if (countdown.value <= 0) { clearInterval(timer); counting.value = false; countBtnText.value = "重新发送" } }, 1000)
		}).catch(() => { counting.value = false; countBtnText.value = "发送验证码" })
	}

	const handleRegister = () => {
		const f = registerForm.value
		if (!f.username) return proxy.$modal.msgError("请输入您的账号")
		if (!f.password) return proxy.$modal.msgError("请输入您的密码")
		if (!f.confirmPassword) return proxy.$modal.msgError("请再次输入您的密码")
		if (f.password !== f.confirmPassword) return proxy.$modal.msgError("两次输入的密码不一致")
		if (!f.email) return proxy.$modal.msgError("请输入邮箱")
		if (!f.emailCode) return proxy.$modal.msgError("请输入邮箱验证码")
		if (!f.code && captchaEnabled.value) return proxy.$modal.msgError("请输入验证码")
		proxy.$modal.loading("注册中，请耐心等待...")
		registerRequset(f).then(() => {
			proxy.$modal.closeLoading()
			proxy.$modal.confirm("恭喜你，您的账号 " + f.username + " 注册成功！").then(r => {
				if (r.confirm) uni.redirectTo({ url: '/pages/login' })
			})
		}).catch(() => { if (captchaEnabled.value) getCode() })
	}

	getCode()
</script>

<style lang="scss">
		page { background: #F0F4F0; }
		.register-container {
			min-height: 100vh;
			display: flex;
			flex-direction: column;
			justify-content: center;
			padding: 0 52rpx;

			.register-header {
				text-align: center;
				margin-bottom: 40rpx;

				.title { font-size: 42rpx; font-weight: 700; color: #2D3436; margin-bottom: 8rpx; }
				.subtitle { font-size: 26rpx; color: #636E72; }
			}

			.register-form {
				background: #fff;
				border-radius: 24rpx;
				padding: 32rpx 30rpx;
				box-shadow: 0 2rpx 16rpx rgba(0,0,0,0.05);

				.form-item {
					margin-bottom: 18rpx;

					.input-wrapper {
						display: flex;
						align-items: center;
						background: #F5F7F5;
						border-radius: 16rpx;
						padding: 16rpx 22rpx;

						.input-icon { font-size: 34rpx; color: #A0B0A4; margin-right: 14rpx; }
						.input { flex: 1; font-size: 28rpx; color: #2D3436; background: transparent; }
					}

					.captcha-wrapper {
						display: flex; align-items: center; gap: 14rpx;
						.captcha-input { flex: 1; }
						.captcha-code {
							width: 200rpx; height: 66rpx; border-radius: 14rpx;
							overflow: hidden; background: #F5F7F5;
							.captcha-img { width: 100%; height: 100%; }
						}
						.send-code-btn {
							width: 200rpx; height: 66rpx; display: flex;
							align-items: center; justify-content: center;
							background: #5B9A6F; color: #fff;
							font-size: 24rpx; font-weight: 500; border-radius: 33rpx;
						}
					}

					.register-btn {
						width: 100%; height: 88rpx; line-height: 88rpx;
						background: #5B9A6F; border-radius: 44rpx;
						color: #fff; font-size: 30rpx; font-weight: 600;
						border: none; padding: 0; text-align: center;
						&::after { border: none; }
					}
				}
			}

			.register-footer {
				text-align: center; padding: 28rpx 0;

				.login-link {
					.text { font-size: 26rpx; color: #636E72; }
					.link { font-size: 26rpx; color: #5B9A6F; font-weight: 600; margin-left: 10rpx; }
				}
			}
		}
	</style>
