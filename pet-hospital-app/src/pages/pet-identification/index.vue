<template>
	<view class="pet-identification-container">
		<!-- 顶部导航 -->
		<view class="header">
			<view class="header-title">宠物识别</view>
			<view class="header-subtitle">上传宠物照片，识别品种信息</view>
		</view>

		<!-- 上传区域 -->
		<view class="upload-section">
			<view class="upload-box" @click="chooseImage">
				<view class="upload-icon" v-if="!imageUrl">
					<image src="/static/images/upload.png" mode="aspectFit" class="icon"></image>
				</view>
				<view class="preview-box" v-else>
					<image :src="imageUrl" mode="aspectFit" class="preview-image"></image>
					<view class="preview-overlay">
						<text class="overlay-text">点击重新选择</text>
					</view>
				</view>
				<view class="upload-tips" v-if="!imageUrl">
					<text class="tip-text">点击选择宠物照片</text>
					<text class="tip-subtext">支持 JPG、PNG 格式，最大10MB</text>
				</view>
			</view>

			<!-- 拍照按钮 -->
			<view class="action-buttons">
				<button class="btn btn-camera" @click="takePhoto">
					<image src="/static/images/camera.png" mode="aspectFit" class="btn-icon"></image>
					<text>拍照</text>
				</button>
				<button class="btn btn-gallery" @click="chooseImage">
					<image src="/static/images/gallery.png" mode="aspectFit" class="btn-icon"></image>
					<text>相册选择</text>
				</button>
			</view>
		</view>

		<!-- 识别按钮 -->
		<view class="identify-section" v-if="imageUrl">
			<button class="btn-identify" :class="{ 'loading': identifying }" @click="identifyPet" :disabled="identifying">
				<text v-if="!identifying">开始识别</text>
				<text v-else>识别中...</text>
			</button>
		</view>

		<!-- 识别结果 -->
		<view class="result-section" v-if="result">
			<view class="result-card">
				<view class="result-header">
					<text class="result-title">识别结果</text>
					<view class="confidence-badge" :class="getConfidenceClass(result.confidence)">
						<text>{{ (result.confidence * 100).toFixed(1) }}%</text>
					</view>
				</view>

				<view class="result-content">
					<view class="breed-info">
						<view class="breed-name">{{ result.breed }}</view>
						<view class="pet-type">
							<image :src="getPetTypeIcon(result.petType)" mode="aspectFit" class="type-icon"></image>
							<text>{{ result.petType }}</text>
						</view>
					</view>

					<!-- 品种描述 -->
					<view class="breed-description" v-if="result.description">
						<text>{{ result.description }}</text>
					</view>

					<!-- 处理时间 -->
					<view class="processing-info">
						<text class="info-label">处理时间:</text>
						<text class="info-value">{{ result.processingTimeMs }}ms</text>
					</view>

					<!-- 备选品种 -->
					<view class="alternative-breeds" v-if="result.alternativeBreeds && result.alternativeBreeds.length > 0">
						<view class="section-title">其他可能品种</view>
						<view class="breed-list">
							<view class="alternative-breed" v-for="(alt, index) in result.alternativeBreeds" :key="index">
								<text class="alt-breed-name">{{ alt.breed }}</text>
								<view class="alt-confidence">
									<view class="confidence-bar" :style="{ width: (alt.confidence * 100) + '%' }"></view>
									<text class="confidence-text">{{ (alt.confidence * 100).toFixed(1) }}%</text>
								</view>
							</view>
						</view>
					</view>

					<!-- 养宠小贴士按钮 -->
					<view class="tips-section" v-if="result">
						<button class="btn-tips" @click="goToPetTips">
							<text class="tips-icon">💡</text>
							<text>查看{{ result.breed }}养护小贴士</text>
						</button>
					</view>

					<!-- 分享按钮 -->
					<view class="action-buttons">
						<button class="btn-share" @click="shareResult">分享结果</button>
						<button class="btn-save" @click="saveResult">保存记录</button>
					</view>
				</view>
			</view>
		</view>

		<!-- 加载状态 -->
		<view class="loading-overlay" v-if="identifying">
			<view class="loading-content">
				<view class="loading-spinner"></view>
				<text class="loading-text">正在识别宠物品种...</text>
				<text class="loading-subtext">请稍候</text>
			</view>
		</view>

		<!-- 使用说明 -->
		<view class="instructions-section">
			<view class="instructions-title">使用说明</view>
			<view class="instruction-item">
				<view class="instruction-icon">📸</view>
				<view class="instruction-text">
					<text class="instruction-title">拍摄清晰照片</text>
					<text class="instruction-desc">确保宠物在光线充足的环境中，面部清晰可见</text>
				</view>
			</view>
			<view class="instruction-item">
				<view class="instruction-icon">🎯</view>
				<view class="instruction-text">
					<text class="instruction-title">对准宠物头部</text>
					<text class="instruction-desc">尽量让宠物的头部占据照片的主要部分</text>
				</view>
			</view>
			<view class="instruction-item">
				<view class="instruction-icon">⚠️</view>
				<view class="instruction-text">
					<text class="instruction-title">注意事项</text>
					<text class="instruction-desc">本识别结果仅供参考，实际品种请以专业鉴定为准</text>
				</view>
			</view>
		</view>
	</view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { identifyPet } from '@/api/pet-identification'

// 响应式数据
const imageUrl = ref('')
const identifying = ref(false)
const result = ref(null)

// 选择图片
const chooseImage = () => {
	uni.chooseImage({
		count: 1,
		sizeType: ['compressed'],
		sourceType: ['album'],
		success: (res) => {
			const tempFilePaths = res.tempFilePaths
			imageUrl.value = tempFilePaths[0]
			result.value = null
		},
		fail: (err) => {
			console.error('选择图片失败:', err)
			uni.showToast({
				title: '选择图片失败',
				icon: 'none'
			})
		}
	})
}

// 拍照
const takePhoto = () => {
	uni.chooseImage({
		count: 1,
		sizeType: ['compressed'],
		sourceType: ['camera'],
		success: (res) => {
			const tempFilePaths = res.tempFilePaths
			imageUrl.value = tempFilePaths[0]
			result.value = null
		},
		fail: (err) => {
			console.error('拍照失败:', err)
			uni.showToast({
				title: '拍照失败',
				icon: 'none'
			})
		}
	})
}

// 识别宠物
const identifyPet = async () => {
	if (!imageUrl.value) {
		uni.showToast({
			title: '请先选择图片',
			icon: 'none'
		})
		return
	}

	identifying.value = true

	try {
		// 上传文件
		const uploadRes = await uni.uploadFile({
			url: `${import.meta.env.VITE_APP_BASE_API || ''}/ai/pet/identify`,
			filePath: imageUrl.value,
			name: 'image',
			header: {
				'Authorization': `Bearer ${uni.getStorageSync('token')}`
			}
		})

		if (uploadRes.statusCode === 200) {
			const data = JSON.parse(uploadRes.data)
			if (data.code === 200) {
				result.value = {
					...data.data,
					processingTimeMs: data.data.processingTimeMs || 0
				}
				uni.showToast({
					title: '识别成功',
					icon: 'success'
				})
			} else {
				uni.showToast({
					title: data.msg || '识别失败',
					icon: 'none'
				})
			}
		} else {
			throw new Error('请求失败')
		}
	} catch (error) {
		console.error('识别失败:', error)
		uni.showToast({
			title: '识别失败，请重试',
			icon: 'none'
		})
	} finally {
		identifying.value = false
	}
}

// 获取置信度样式类
const getConfidenceClass = (confidence) => {
	if (confidence >= 0.8) return 'high-confidence'
	if (confidence >= 0.6) return 'medium-confidence'
	return 'low-confidence'
}

// 获取宠物类型图标
const getPetTypeIcon = (petType) => {
	if (petType === '狗') return '/static/images/dog-icon.png'
	if (petType === '猫') return '/static/images/cat-icon.png'
	return '/static/images/pet-icon.png'
}

// 分享结果
const shareResult = () => {
	if (!result.value) return

	uni.share({
		provider: 'weixin',
		scene: 'WXSceneSession',
		type: 0,
		title: `我的宠物是${result.value.breed}！`,
		summary: `使用宠物医院App识别，置信度${(result.value.confidence * 100).toFixed(1)}%`,
		imageUrl: imageUrl.value,
		success: () => {
			uni.showToast({
				title: '分享成功',
				icon: 'success'
			})
		},
		fail: (err) => {
			console.error('分享失败:', err)
			uni.showToast({
				title: '分享失败',
				icon: 'none'
			})
		}
	})
}

// 保存结果
const saveResult = () => {
	if (!result.value) return

	uni.showModal({
		title: '保存记录',
		content: '是否将识别结果保存到您的记录中？',
		success: (res) => {
			if (res.confirm) {
				// 这里可以调用API保存记录
				uni.showToast({
					title: '保存成功',
					icon: 'success'
				})
			}
		}
	})
}

// 跳转到养宠小贴士页面
const goToPetTips = () => {
    if (!result.value || !result.value.breed) return
    uni.navigateTo({
        url: `/pages/pet-identification/tips?breed=${encodeURIComponent(result.value.breed)}&type=${encodeURIComponent(result.value.petType || '')}`
    })
}

// 页面加载
onLoad(() => {
	console.log('宠物识别页面加载')
})
</script>

<style lang="scss" scoped>
.pet-identification-container {
	padding: 20rpx;
	min-height: 100vh;
	background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.header {
	text-align: center;
	margin-bottom: 40rpx;
	padding-top: 40rpx;

	.header-title {
		font-size: 48rpx;
		font-weight: bold;
		color: #333;
		margin-bottom: 10rpx;
	}

	.header-subtitle {
		font-size: 28rpx;
		color: #666;
	}
}

.upload-section {
	background: white;
	border-radius: 20rpx;
	padding: 40rpx;
	margin-bottom: 30rpx;
	box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.1);

	.upload-box {
		height: 400rpx;
		border: 4rpx dashed #ddd;
		border-radius: 20rpx;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		position: relative;
		overflow: hidden;
		margin-bottom: 30rpx;

		.upload-icon {
			width: 120rpx;
			height: 120rpx;
			margin-bottom: 20rpx;

			.icon {
				width: 100%;
				height: 100%;
			}
		}

		.preview-box {
			width: 100%;
			height: 100%;
			position: relative;

			.preview-image {
				width: 100%;
				height: 100%;
				object-fit: contain;
			}

			.preview-overlay {
				position: absolute;
				bottom: 0;
				left: 0;
				right: 0;
				background: rgba(0, 0, 0, 0.7);
				padding: 20rpx;
				text-align: center;

				.overlay-text {
					color: white;
					font-size: 28rpx;
				}
			}
		}

		.upload-tips {
			text-align: center;

			.tip-text {
				display: block;
				font-size: 32rpx;
				color: #333;
				margin-bottom: 10rpx;
			}

			.tip-subtext {
				font-size: 24rpx;
				color: #999;
			}
		}
	}

	.action-buttons {
		display: flex;
		justify-content: center;
		gap: 30rpx;

		.btn {
			flex: 1;
			background: #f8f9fa;
			border: 2rpx solid #e9ecef;
			border-radius: 10rpx;
			padding: 20rpx;
			display: flex;
			flex-direction: column;
			align-items: center;
			justify-content: center;

			.btn-icon {
				width: 60rpx;
				height: 60rpx;
				margin-bottom: 10rpx;
			}

			text {
				font-size: 28rpx;
				color: #495057;
			}
		}

		.btn-camera {
			background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
			border: none;

			text {
				color: white;
			}
		}

		.btn-gallery {
			background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
			border: none;

			text {
				color: white;
			}
		}
	}
}

.identify-section {
	margin-bottom: 30rpx;

	.btn-identify {
		background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
		color: white;
		border: none;
		border-radius: 50rpx;
		padding: 30rpx;
		font-size: 32rpx;
		font-weight: bold;

		&.loading {
			opacity: 0.7;
		}

		&:disabled {
			opacity: 0.5;
		}
	}
}

.result-section {
	.result-card {
		background: white;
		border-radius: 20rpx;
		padding: 30rpx;
		box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.1);
		margin-bottom: 30rpx;

		.result-header {
			display: flex;
			justify-content: space-between;
			align-items: center;
			margin-bottom: 30rpx;
			padding-bottom: 20rpx;
			border-bottom: 2rpx solid #f1f3f5;

			.result-title {
				font-size: 36rpx;
				font-weight: bold;
				color: #333;
			}

			.confidence-badge {
				padding: 8rpx 20rpx;
				border-radius: 20rpx;
				font-size: 24rpx;
				font-weight: bold;

				&.high-confidence {
					background: #d4edda;
					color: #155724;
				}

				&.medium-confidence {
					background: #fff3cd;
					color: #856404;
				}

				&.low-confidence {
					background: #f8d7da;
					color: #721c24;
				}
			}
		}

		.result-content {
			.breed-info {
				margin-bottom: 30rpx;

				.breed-name {
					font-size: 48rpx;
					font-weight: bold;
					color: #333;
					margin-bottom: 10rpx;
				}

				.pet-type {
					display: flex;
					align-items: center;
					gap: 10rpx;

					.type-icon {
						width: 40rpx;
						height: 40rpx;
					}

					text {
						font-size: 28rpx;
						color: #666;
					}
				}
			}

			.breed-description {
				background: #f8f9fa;
				padding: 20rpx;
				border-radius: 10rpx;
				margin-bottom: 30rpx;
				font-size: 28rpx;
				color: #495057;
				line-height: 1.5;
			}

			.processing-info {
				display: flex;
				justify-content: space-between;
				margin-bottom: 30rpx;
				padding: 20rpx;
				background: #f1f3f5;
				border-radius: 10rpx;

				.info-label {
					font-size: 28rpx;
					color: #666;
				}

				.info-value {
					font-size: 28rpx;
					color: #333;
					font-weight: bold;
				}
			}

			.alternative-breeds {
				margin-bottom: 30rpx;

				.section-title {
					font-size: 32rpx;
					font-weight: bold;
					color: #333;
					margin-bottom: 20rpx;
				}

				.breed-list {
					.alternative-breed {
						margin-bottom: 20rpx;

						.alt-breed-name {
							display: block;
							font-size: 28rpx;
							color: #495057;
							margin-bottom: 10rpx;
						}

						.alt-confidence {
							position: relative;
							height: 30rpx;
							background: #e9ecef;
							border-radius: 15rpx;
							overflow: hidden;

							.confidence-bar {
								position: absolute;
								top: 0;
								left: 0;
								height: 100%;
								background: linear-gradient(90deg, #4facfe, #00f2fe);
								border-radius: 15rpx;
								transition: width 0.3s ease;
							}

							.confidence-text {
								position: absolute;
								right: 15rpx;
								top: 50%;
								transform: translateY(-50%);
								font-size: 22rpx;
								color: #495057;
								font-weight: bold;
							}
						}
					}
				}
			}

			.tips-section {
				margin-bottom: 30rpx;

				.btn-tips {
					width: 100%;
					background: linear-gradient(135deg, #f39c12 0%, #e74c3c 100%);
					color: white;
					border: none;
					border-radius: 15rpx;
					padding: 25rpx;
					font-size: 30rpx;
					font-weight: bold;
					display: flex;
					align-items: center;
					justify-content: center;
					gap: 15rpx;
					box-shadow: 0 6rpx 20rpx rgba(243, 156, 18, 0.3);

					.tips-icon {
						font-size: 36rpx;
					}
				}
			}

			.action-buttons {
				display: flex;
				gap: 20rpx;

				.btn-share {
					flex: 1;
					background: linear-gradient(135deg, #6a11cb 0%, #2575fc 100%);
					color: white;
					border: none;
					border-radius: 10rpx;
					padding: 20rpx;
					font-size: 28rpx;
				}

				.btn-save {
					flex: 1;
					background: linear-gradient(135deg, #ff9a9e 0%, #fad0c4 100%);
					color: white;
					border: none;
					border-radius: 10rpx;
					padding: 20rpx;
					font-size: 28rpx;
				}
			}
		}
	}
}

.loading-overlay {
	position: fixed;
	top: 0;
	left: 0;
	right: 0;
	bottom: 0;
	background: rgba(0, 0, 0, 0.7);
	display: flex;
	align-items: center;
	justify-content: center;
	z-index: 1000;

	.loading-content {
		background: white;
		border-radius: 20rpx;
		padding: 60rpx;
		text-align: center;
		max-width: 500rpx;

		.loading-spinner {
			width: 80rpx;
			height: 80rpx;
			border: 8rpx solid #f3f3f3;
			border-top: 8rpx solid #4facfe;
			border-radius: 50%;
			animation: spin 1s linear infinite;
			margin: 0 auto 30rpx;
		}

		.loading-text {
			display: block;
			font-size: 32rpx;
			color: #333;
			margin-bottom: 10rpx;
			font-weight: bold;
		}

		.loading-subtext {
			font-size: 24rpx;
			color: #666;
		}
	}
}

@keyframes spin {
	0% { transform: rotate(0deg); }
	100% { transform: rotate(360deg); }
}

.instructions-section {
	background: white;
	border-radius: 20rpx;
	padding: 30rpx;
	box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.1);

	.instructions-title {
		font-size: 32rpx;
		font-weight: bold;
		color: #333;
		margin-bottom: 30rpx;
	}

	.instruction-item {
		display: flex;
		align-items: flex-start;
		margin-bottom: 30rpx;

		&:last-child {
			margin-bottom: 0;
		}

		.instruction-icon {
			font-size: 40rpx;
			margin-right: 20rpx;
			flex-shrink: 0;
		}

		.instruction-text {
			flex: 1;

			.instruction-title {
				display: block;
				font-size: 28rpx;
				color: #333;
				font-weight: bold;
				margin-bottom: 5rpx;
			}

			.instruction-desc {
				display: block;
				font-size: 24rpx;
				color: #666;
				line-height: 1.4;
			}
		}
	}
}
</style>