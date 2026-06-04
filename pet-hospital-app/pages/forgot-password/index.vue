<template>
	<view class="forgot-container">
		<view class="forgot-header">
			<view class="title">重置密码</view>
			<view class="subtitle">请输入注册时使用的邮箱</view>
		</view>

		<view class="forgot-form">
			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-email input-icon"></view>
					<input
						v-model="email"
						class="input"
						type="text"
						placeholder="请输入注册邮箱"
						maxlength="50"
					/>
				</view>
			</view>

			<view class="form-item">
				<view class="captcha-wrapper">
					<view class="input-wrapper captcha-input">
						<view class="iconfont icon-code input-icon"></view>
						<input
							v-model="code"
							type="number"
							class="input"
							placeholder="请输入验证码"
							maxlength="6"
						/>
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
					<input
						v-model="password"
						type="password"
						class="input"
						placeholder="请输入新密码"
						maxlength="20"
					/>
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-password input-icon"></view>
					<input
						v-model="confirmPassword"
						type="password"
						class="input"
						placeholder="请再次输入新密码"
						maxlength="20"
					/>
				</view>
			</view>

			<view class="form-item">
				<button @click="handleReset" class="reset-btn">重置密码</button>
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
	import {
		ref,
		getCurrentInstance
	} from 'vue'
	import {
		sendResetCode,
		resetPassword
	} from '@/api/login'

	const { proxy } = getCurrentInstance();

	const email = ref('');
	const code = ref('');
	const password = ref('');
	const confirmPassword = ref('');
	const counting = ref(false);
	const countdown = ref(60);
	const countBtnText = ref("发送验证码");
	let timer = null;

	const handleBackLogin = () => {
		proxy.$tab.redirectTo('/pages/login')
	}

	const sendCode = () => {
		if (!email.value) {
			proxy.$modal.msgError("请先输入邮箱")
			return
		}
		if (!/^[\w.\-]+@[\w\-]+(\.[\w\-]+)+$/.test(email.value)) {
			proxy.$modal.msgError("邮箱格式不正确")
			return
		}
		if (counting.value) return

		counting.value = true
		countdown.value = 60
		countBtnText.value = "发送中..."
		sendResetCode(email.value).then(() => {
			proxy.$modal.msgSuccess("验证码已发送")
			timer = setInterval(() => {
				countdown.value--
				if (countdown.value <= 0) {
					clearInterval(timer)
					counting.value = false
					countBtnText.value = "重新发送"
				}
			}, 1000)
		}).catch(() => {
			counting.value = false
			countBtnText.value = "发送验证码"
		})
	}

	const handleReset = async () => {
		if (!email.value) {
			proxy.$modal.msgError("请输入邮箱")
		} else if (!code.value) {
			proxy.$modal.msgError("请输入验证码")
		} else if (!password.value) {
			proxy.$modal.msgError("请输入新密码")
		} else if (!confirmPassword.value) {
			proxy.$modal.msgError("请再次输入新密码")
		} else if (password.value !== confirmPassword.value) {
			proxy.$modal.msgError("两次输入的密码不一致")
		} else if (password.value.length < 5 || password.value.length > 20) {
			proxy.$modal.msgError("密码长度必须在5到20个字符之间")
		} else {
			proxy.$modal.loading("重置中，请耐心等待...")
			resetPassword(email.value, code.value, password.value).then(() => {
				proxy.$modal.closeLoading()
				proxy.$modal.confirm("密码重置成功！请使用新密码登录。").then(res => {
					if (res.confirm) {
						uni.redirectTo({ url: '/pages/login' })
					}
				})
			}).catch(() => {
				proxy.$modal.closeLoading()
			})
		}
	}
</script>

<style lang="scss">
	page {
		background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
		
	}

	.forgot-container {
		padding: 0 30rpx;

		.forgot-header {
			text-align: center;
			padding: 40rpx 0 30rpx;

			.logo {
				width: 160rpx;
				height: 160rpx;
				border-radius: 20rpx;
				margin: 0 auto 30rpx;
				background: white;
				padding: 20rpx;
				box-shadow: 0 8rpx 20rpx rgba(0, 0, 0, 0.1);
			}

			.title {
				font-size: 40rpx;
				font-weight: 600;
				color: white;
				margin-bottom: 15rpx;
			}

			.subtitle {
				font-size: 28rpx;
				color: rgba(255, 255, 255, 0.9);
			}
		}

		.forgot-form {
			background: white;
			border-radius: 20rpx;
			padding: 30rpx;
			box-shadow: 0 8rpx 40rpx rgba(0, 0, 0, 0.15);

			.form-item {
				margin-bottom: 20rpx;

				.input-wrapper {
					display: flex;
					align-items: center;
					background: #f8f9fa;
					border-radius: 15rpx;
					padding: 20rpx 25rpx;

					.input-icon {
						font-size: 36rpx;
						color: #6c757d;
						margin-right: 15rpx;
					}

					.input {
						flex: 1;
						font-size: 28rpx;
						color: #333;
						background: transparent;
					}
				}

				.captcha-wrapper {
					display: flex;
					align-items: center;
					gap: 20rpx;

					.captcha-input {
						flex: 1;
					}

					.send-code-btn {
						width: 220rpx;
						height: 70rpx;
						display: flex;
						align-items: center;
						justify-content: center;
						background: #667eea;
						color: white;
						font-size: 24rpx;
						border-radius: 15rpx;
					}
				}

				.reset-btn {
					width: 100%;
					height: 80rpx;
					background: linear-gradient(135deg, #FF9800 0%, #F57C00 100%);
					border-radius: 15rpx;
					color: white;
					font-size: 32rpx;
					font-weight: 500;
					border: none;
					box-shadow: 0 8rpx 20rpx rgba(255, 152, 0, 0.3);
				}
			}
		}

		.forgot-footer {
			text-align: center;
			padding: 40rpx 0;

			.login-link {
				.text {
					font-size: 26rpx;
					color: rgba(255, 255, 255, 0.8);
				}

				.link {
					font-size: 26rpx;
					color: white;
					margin-left: 10rpx;
					text-decoration: underline;
				}
			}
		}
	}
</style>
