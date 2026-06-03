<template>
    <view class="tips-container">
        <!-- 品种信息头部 -->
        <view class="breed-header">
            <view class="breed-name">{{ breed }}</view>
            <view class="breed-type" v-if="petType">
                <text class="type-tag">{{ petType }}</text>
            </view>
        </view>

        <!-- 加载状态 -->
        <view class="tips-content" v-if="loading">
            <view class="loading-box">
                <view class="loading-spinner"></view>
                <text class="loading-text">正在为您生成{{ breed }}的养护小贴士...</text>
            </view>
        </view>

        <!-- Tips展示区域 (SSE流式) -->
        <view class="tips-content" v-else-if="tipsContent">
            <scroll-view class="tips-scroll" scroll-y>
                <view class="tips-markdown">
                    <rich-text :nodes="tipsContent"></rich-text>
                </view>
            </scroll-view>
        </view>

        <!-- 空状态 -->
        <view class="tips-content empty-state" v-else>
            <view class="empty-icon">🐾</view>
            <text class="empty-title">想了解{{ breed }}的养护知识？</text>
            <text class="empty-desc">点击下方按钮，AI将为您生成专属养护小贴士</text>
        </view>

        <!-- 底部操作区 -->
        <view class="bottom-bar">
            <view class="quick-questions" v-if="!tipsContent && !loading">
                <text class="quick-title">快速提问：</text>
                <view class="quick-tags">
                    <view class="quick-tag" @click="askQuick('日常喂养和饮食注意事项')">🍖 喂养指南</view>
                    <view class="quick-tag" @click="askQuick('毛发护理和清洁方法')">✨ 毛发护理</view>
                    <view class="quick-tag" @click="askQuick('常见健康问题和预防')">🏥 健康管理</view>
                    <view class="quick-tag" @click="askQuick('运动和日常互动建议')">🎾 运动互动</view>
                </view>
            </view>

            <view class="input-row" v-if="!tipsContent && !loading">
                <input
                    class="custom-input"
                    v-model="question"
                    :placeholder="'关于' + breed + '，你想了解什么？'"
                    @confirm="getTips"
                />
                <button class="btn-send" @click="getTips" :disabled="loading">
                    <text>发送</text>
                </button>
            </view>

            <button class="btn-get-tips" v-if="!tipsContent && !loading && !question" @click="getTips">
                <text>🔍 获取{{ breed }}养护小贴士</text>
            </button>

            <button class="btn-reask" v-if="tipsContent && !loading" @click="resetAndReask">
                <text>继续提问</text>
            </button>
        </view>
    </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad, onUnload } from '@dcloudio/uni-app'
import config from '@/config'
import { getToken } from '@/utils/auth'

// URL参数
const breed = ref('')
const petType = ref('')

// 状态
const loading = ref(false)
const tipsContent = ref('')
const question = ref('')

onLoad((options) => {
    if (options.breed) {
        breed.value = decodeURIComponent(options.breed)
    }
    if (options.type) {
        petType.value = decodeURIComponent(options.type)
    }
})

// SSE连接实例
let eventSource = null

// 获取养护小贴士（连接Agent SSE）
const getTips = () => {
    if (loading.value) return

    loading.value = true
    tipsContent.value = ''

    const query = question.value || ''

    // 直接连Python Agent SSE（端口8000）
    let sseUrl = `http://localhost:8000/tips/agent-sse?breed=${encodeURIComponent(breed.value)}&question=${encodeURIComponent(query)}`

    // 关闭之前的连接
    if (eventSource) {
        eventSource.close()
    }

    eventSource = new EventSource(sseUrl)

    eventSource.onmessage = (event) => {
        if (event.data === '[DONE]') {
            eventSource.close()
            loading.value = false
            return
        }
        if (event.data && event.data.trim()) {
            tipsContent.value += event.data
        }
    }

    eventSource.onerror = () => {
        eventSource.close()
        loading.value = false
        if (!tipsContent.value) {
            tipsContent.value = '<p style="text-align:center;color:#e74c3c;padding:40rpx;">❌ 获取养护小贴士失败<br/>请检查网络连接后重试</p>'
        }
    }
}

// 快捷提问
const askQuick = (q) => {
    question.value = q
    getTips()
}

// 重置继续提问
const resetAndReask = () => {
    tipsContent.value = ''
    question.value = ''
}

// 页面卸载时关闭SSE连接
onUnload(() => {
    if (eventSource) {
        eventSource.close()
    }
})
</script>

<style lang="scss" scoped>
.tips-container {
    display: flex;
    flex-direction: column;
    height: 100vh;
    background: linear-gradient(135deg, #fef9e7 0%, #fdebd0 100%);
}

.breed-header {
    background: linear-gradient(135deg, #f39c12 0%, #e74c3c 100%);
    padding: 40rpx 30rpx;
    text-align: center;
    box-shadow: 0 4rpx 16rpx rgba(243, 156, 18, 0.3);

    .breed-name {
        font-size: 48rpx;
        font-weight: bold;
        color: white;
        margin-bottom: 10rpx;
    }

    .type-tag {
        background: rgba(255,255,255,0.3);
        padding: 6rpx 24rpx;
        border-radius: 20rpx;
        font-size: 24rpx;
        color: white;
    }
}

.tips-content {
    flex: 1;
    overflow: hidden;

    .loading-box {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 100%;
        gap: 30rpx;

        .loading-spinner {
            width: 80rpx;
            height: 80rpx;
            border: 6rpx solid #fdebd0;
            border-top: 6rpx solid #f39c12;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }

        .loading-text {
            font-size: 28rpx;
            color: #e67e22;
        }
    }

    .tips-scroll {
        height: 100%;
        padding: 30rpx;

        .tips-markdown {
            background: white;
            border-radius: 16rpx;
            padding: 30rpx;
            min-height: 200rpx;
            box-shadow: 0 2rpx 12rpx rgba(0,0,0,0.06);
        }
    }
}

.empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 20rpx;
    padding: 60rpx;

    .empty-icon {
        font-size: 100rpx;
    }

    .empty-title {
        font-size: 32rpx;
        font-weight: bold;
        color: #e67e22;
    }

    .empty-desc {
        font-size: 26rpx;
        color: #999;
    }
}

.bottom-bar {
    background: white;
    padding: 20rpx 30rpx 40rpx;
    box-shadow: 0 -2rpx 12rpx rgba(0,0,0,0.06);

    .quick-questions {
        margin-bottom: 20rpx;

        .quick-title {
            font-size: 24rpx;
            color: #999;
            margin-bottom: 15rpx;
            display: block;
        }

        .quick-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 15rpx;

            .quick-tag {
                background: #fff5ee;
                color: #e67e22;
                padding: 12rpx 24rpx;
                border-radius: 30rpx;
                font-size: 26rpx;
                border: 1rpx solid #fdebd0;
            }
        }
    }

    .input-row {
        display: flex;
        gap: 15rpx;
        align-items: center;

        .custom-input {
            flex: 1;
            border: 1rpx solid #eee;
            border-radius: 40rpx;
            padding: 20rpx 30rpx;
            font-size: 28rpx;
            background: #f8f9fa;
        }

        .btn-send {
            background: linear-gradient(135deg, #f39c12, #e74c3c);
            color: white;
            border: none;
            border-radius: 40rpx;
            padding: 20rpx 35rpx;
            font-size: 28rpx;
            font-weight: bold;
        }
    }

    .btn-get-tips {
        width: 100%;
        background: linear-gradient(135deg, #f39c12 0%, #e74c3c 100%);
        color: white;
        border: none;
        border-radius: 50rpx;
        padding: 28rpx;
        font-size: 32rpx;
        font-weight: bold;
        box-shadow: 0 6rpx 20rpx rgba(243, 156, 18, 0.3);
    }

    .btn-reask {
        width: 100%;
        background: #fff5ee;
        color: #e67e22;
        border: 1rpx solid #fdebd0;
        border-radius: 50rpx;
        padding: 24rpx;
        font-size: 28rpx;
    }
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
</style>
