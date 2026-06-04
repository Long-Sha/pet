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
					<input
						v-model="registerForm.username"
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
						v-model="registerForm.password"
						type="password"
						class="input"
						placeholder="请输入密码"
						maxlength="20"
					/>
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-password input-icon"></view>
					<input
						v-model="registerForm.confirmPassword"
						type="password"
						class="input"
						placeholder="请再次输入密码"
						maxlength="20"
					/>
				</view>
			</view>

			<view class="form-item">
				<view class="input-wrapper">
					<view class="iconfont icon-email input-icon"></view>
					<input
						v-model="registerForm.email"
						class="input"
						type="text"
						placeholder="请输入邮箱"
						maxlength="50"
					/>
				</view>
			</view>

			<view class="form-item">
				<view class="captcha-wrapper">
					<view class="input-wrapper captcha-input">
						<view class="iconfont icon-code input-icon"></view>
						<input
							v-model="registerForm.emailCode"
							type="number"
							class="input"
							placeholder="请输入邮箱验证码"
							maxlength="6"
						/>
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
						<input
							v-model="registerForm.code"
							type="number"
							class="input"
							placeholder="请输入图形验证码"
							maxlength="4"
						/>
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
	import {
		ref,
		getCurrentInstance
	} from 'vue'
	import {
		getCodeImg,
		register as registerRequset,
		sendVerifyCode
	} from '@/api/login'

	const {
		proxy
	} = getCurrentInstance();

	const codeUrl = ref('');
	const captchaEnabled = ref(false);
	const registerForm = ref({
		username: "",
		password: "",
		confirmPassword: "",
		email: "",
		emailCode: "",
		code: "",
		uuid: ''
	});
	const counting = ref(false);
	const countdown = ref(60);
	const countBtnText = ref("发送验证码");
	let timer = null;

	const handleUserLogin = () => {
		proxy.$tab.redirectTo('/pages/login')
	}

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
		if (!email) {
			proxy.$modal.msgError("请先输入邮箱")
			return
		}
		if (!/^[\w.\-]+@[\w\-]+(\.[\w\-]+)+$/.test(email)) {
			proxy.$modal.msgError("邮箱格式不正确")
			return
		}
		if (counting.value) return

		counting.value = true
		countdown.value = 60
		countBtnText.value = "发送中..."
		sendVerifyCode(email).then(() => {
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

	const handleRegister = async () => {
		if (registerForm.value.username === "") {
			proxy.$modal.msgError("请输入您的账号")
		} else if (registerForm.value.password === "") {
			proxy.$modal.msgError("请输入您的密码")
		} else if (registerForm.value.confirmPassword === "") {
			proxy.$modal.msgError("请再次输入您的密码")
		} else if (registerForm.value.password !== registerForm.value.confirmPassword) {
			proxy.$modal.msgError("两次输入的密码不一致")
		} else if (registerForm.value.email === "") {
			proxy.$modal.msgError("请输入邮箱")
		} else if (registerForm.value.emailCode === "") {
			proxy.$modal.msgError("请输入邮箱验证码")
		} else if (registerForm.value.code === "" && captchaEnabled.value) {
			proxy.$modal.msgError("请输入验证码")
		} else {
			proxy.$modal.loading("注册中，请耐心等待...")
			register()
		}
	}

	const register = async () => {
		registerRequset(registerForm.value).then(res => {
			proxy.$modal.closeLoading()
			proxy.$modal.confirm("恭喜你，您的账号 " + registerForm.value.username + " 注册成功！").then(res => {
				if (res.confirm) {
					uni.redirectTo({
						url: `/pages/login`
					});
				}
			})
		}).catch(() => {
			if (captchaEnabled.value) {
				getCode()
			}
		})
	}

	getCode();
</script>

<style lang="scss">
	page {
		background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
		
	}

	.register-container {
		padding: 0 30rpx;

		.register-header {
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

		.register-form {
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

					.captcha-code {
						width: 220rpx;
						height: 70rpx;
						border-radius: 15rpx;
						background: #f8f9fa;

						.captcha-img {
							width: 100%;
							height: 100%;
						}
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

				.register-btn {
					width: 100%;
					height: 80rpx;
					background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
					border-radius: 15rpx;
					color: white;
					font-size: 32rpx;
					font-weight: 500;
					border: none;
					box-shadow: 0 8rpx 20rpx rgba(102, 126, 234, 0.3);
				}
			}
		}

		.register-footer {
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
