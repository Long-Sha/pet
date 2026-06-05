<template>
	<view class="forgot-container">
		<view class="forgot-header">
			<view class="title">重置密码</view>
			<view class="subtitle">输入账号和注册邮箱获取验证码</view>
		</view>

		<view class="forgot-form">
			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-user input-icon"></view>
					<input v-model="username" class="input" type="text" placeholder="请输入账号" maxlength="30" />
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-email input-icon"></view>
					<input v-model="email" class="input" type="text" placeholder="请输入注册邮箱" maxlength="50" />
				</view>
			</view>

			<view class="form-item">
				<view class="captcha-wrapper">
					<view class="input-wrapper captcha-input">
						<view class="iconfont icon-code input-icon"></view>
						<input v-model="code" type="number" class="input" placeholder="请输入验证码" maxlength="6" />
					</view>
					<view class="captcha-code send-code-btn" @click="sendCode">
						<text v-if="!counting">{{ countBtnText }}</text>
						<text v-else>{{ countdown }}s后重发</text>
					</view>
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-password input-icon"></view>
					<input v-model="password" type="password" class="input" placeholder="请输入新密码" maxlength="20" />
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-password input-icon"></view>
					<input v-model="confirmPassword" type="password" class="input" placeholder="请再次输入新密码" maxlength="20" />
				</view>
			</view>

			<view class="form-item">
				<button @click="handleReset" class="forgot-btn">重置密码</button>
			</view>
		</view>

		<view class="forgot-footer">
			<view class="login-link">
				<text class="text">想起密码了？</text>
				<text @click="handleBackLogin" class="link">返回登录</text>
			</view>
		</view>
	</view>
</template>

<script setup>
	import { ref, getCurrentInstance } from 'vue'
	import { sendResetCode, resetPassword } from '@/api/login'

	const { proxy } = getCurrentInstance()
	const username = ref('')
	const email = ref('')
	const code = ref('')
	const password = ref('')
	const confirmPassword = ref('')
	const counting = ref(false)
	const countdown = ref(60)
	const countBtnText = ref("发送验证码")
	let timer = null

	const handleBackLogin = () => proxy.$tab.redirectTo('/pages/login')

	const sendCode = () => {
		if (!username.value) return proxy.$modal.msgError("请输入账号")
		if (!email.value) return proxy.$modal.msgError("请先输入邮箱")
		if (!/^[\w.\-]+@[\w\-]+(\.[\w\-]+)+$/.test(email.value)) return proxy.$modal.msgError("邮箱格式不正确")
		if (counting.value) return
		counting.value = true; countdown.value = 60; countBtnText.value = "发送中..."
		sendResetCode(username.value, email.value).then(() => {
			proxy.$modal.msgSuccess("验证码已发送")
			timer = setInterval(() => { countdown.value--; if (countdown.value <= 0) { clearInterval(timer); counting.value = false; countBtnText.value = "重新发送" } }, 1000)
		}).catch(() => { counting.value = false; countBtnText.value = "发送验证码" })
	}

	const handleReset = () => {
		if (!username.value) return proxy.$modal.msgError("请输入账号")
		if (!email.value) return proxy.$modal.msgError("请输入邮箱")
		if (!code.value) return proxy.$modal.msgError("请输入验证码")
		if (!password.value) return proxy.$modal.msgError("请输入新密码")
		if (!confirmPassword.value) return proxy.$modal.msgError("请再次输入新密码")
		if (password.value !== confirmPassword.value) return proxy.$modal.msgError("两次输入的密码不一致")
		if (password.value.length < 5 || password.value.length > 20) return proxy.$modal.msgError("密码长度必须在5到20个字符之间")
		proxy.$modal.loading("重置中，请耐心等待...")
		resetPassword(username.value, email.value, code.value, password.value).then(() => {
			proxy.$modal.closeLoading()
			proxy.$modal.confirm("密码重置成功！请使用新密码登录。").then(r => { if (r.confirm) uni.redirectTo({ url: '/pages/login' }) })
		}).catch(() => proxy.$modal.closeLoading())
	}
</script>

<style lang="scss">
		page { background: #F0F4F0; }
		.forgot-container {
			min-height: 100vh;
			display: flex;
			flex-direction: column;
			justify-content: center;
			padding: 0 52rpx;

			.forgot-header {
				text-align: center;
				margin-bottom: 50rpx;

				.title { font-size: 44rpx; font-weight: 700; color: #2D3436; margin-bottom: 8rpx; }
				.subtitle { font-size: 26rpx; color: #636E72; }
			}

			.forgot-form {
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
						.send-code-btn {
							width: 210rpx; height: 70rpx; display: flex;
							align-items: center; justify-content: center;
							background: #5B9A6F; color: #fff;
							font-size: 24rpx; font-weight: 500; border-radius: 35rpx;
						}
					}

					.forgot-btn {
						width: 100%; height: 92rpx; line-height: 92rpx;
						background: #5B9A6F; border-radius: 46rpx;
						color: #fff; font-size: 32rpx; font-weight: 600;
						border: none; margin-top: 8rpx;
						padding: 0; text-align: center;
						&::after { border: none; }
					}
				}
			}

			.forgot-footer {
				text-align: center; padding: 32rpx 0;

				.login-link {
					.text { font-size: 26rpx; color: #636E72; }
					.link { font-size: 26rpx; color: #5B9A6F; font-weight: 600; margin-left: 10rpx; }
				}
			}
		}
	</style>
