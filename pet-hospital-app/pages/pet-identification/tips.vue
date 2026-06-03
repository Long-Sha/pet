<template>
    <view class="tips-container">
        <!-- 品种信息头部 -->
        <view class="breed-header">
            <view class="header-icon">🐾</view>
            <view class="breed-name">{{ breed }}</view>
            <view class="breed-type" v-if="petType">{{ petType }}</view>
        </view>

        <!-- 加载状态 -->
        <view class="tips-body" v-if="loading">
            <view class="loading-dots">
                <view class="dot"></view>
                <view class="dot"></view>
                <view class="dot"></view>
            </view>
            <text class="loading-text">正在为{{ breed }}整理养护贴士...</text>
        </view>

        <!-- 空状态 -->
        <view class="tips-body empty-state" v-else-if="!tipsContent">
            <view class="empty-icon">🌸</view>
            <text class="empty-title">想了解{{ breed }}的养护知识？</text>
            <text class="empty-desc">AI助手已准备就绪</text>

            <view class="quick-cards">
                <view class="quick-card" @click="askQuick('日常喂养和饮食注意事项')">
                    <text class="card-icon">🍖</text>
                    <text class="card-text">喂养指南</text>
                </view>
                <view class="quick-card" @click="askQuick('毛发护理和清洁方法')">
                    <text class="card-icon">✨</text>
                    <text class="card-text">毛发护理</text>
                </view>
                <view class="quick-card" @click="askQuick('常见健康问题和预防')">
                    <text class="card-icon">💚</text>
                    <text class="card-text">健康管理</text>
                </view>
                <view class="quick-card" @click="askQuick('运动和日常互动建议')">
                    <text class="card-icon">🎾</text>
                    <text class="card-text">运动互动</text>
                </view>
            </view>

            <view class="input-row">
                <input
                    class="custom-input"
                    v-model="question"
                    :placeholder="'关于' + breed + '，还想了解什么？'"
                    @confirm="getTips"
                />
                <view class="btn-send" @click="getTips">
                    <text class="send-icon">➤</text>
                </view>
            </view>
        </view>

        <!-- Tips展示区域 -->
        <view class="tips-body" v-else>
            <scroll-view class="tips-scroll" scroll-y>
                <view class="tips-card">
                    <text class="tips-text">{{ tipsContent }}</text>
                </view>
            </scroll-view>

            <view class="result-actions">
                <view class="input-row" v-if="!loading">
                    <input
                        class="custom-input"
                        v-model="question"
                        :placeholder="'继续追问...'"
                        @confirm="getTips"
                    />
                    <view class="btn-send" @click="getTips">
                        <text class="send-icon">➤</text>
                    </view>
                </view>
            </view>
        </view>
    </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad, onUnload } from '@dcloudio/uni-app'

const breed = ref('')
const petType = ref('')
const loading = ref(false)
const tipsContent = ref('')
const question = ref('')

onLoad((options) => {
    if (options.breed) breed.value = decodeURIComponent(options.breed)
    if (options.type) petType.value = decodeURIComponent(options.type)
})

let eventSource = null

const getTips = () => {
    if (loading.value) return
    loading.value = true
    tipsContent.value = ''

    const query = question.value || ''
    const sseUrl = `http://localhost:8000/tips/agent-sse?breed=${encodeURIComponent(breed.value)}&question=${encodeURIComponent(query)}`

    if (eventSource) eventSource.close()

    eventSource = new EventSource(sseUrl)

    eventSource.onmessage = (event) => {
        if (event.data === '[DONE]') {
            eventSource.close()
            loading.value = false
            return
        }
        // 不要trim，否则会丢失换行符\n
        if (event.data) {
            tipsContent.value += event.data
        }
    }

    eventSource.onerror = () => {
        eventSource.close()
        loading.value = false
        if (!tipsContent.value) {
            tipsContent.value = '获取失败，请检查网络后重试'
        }
    }
}

const askQuick = (q) => {
    question.value = q
    getTips()
}

onUnload(() => {
    if (eventSource) eventSource.close()
})
</script>

<style lang="scss" scoped>
.tips-container {
    display: flex;
    flex-direction: column;
    height: 100vh;
    background: #f5f9f6;
}

.breed-header {
    background: linear-gradient(160deg, #a8d8b9 0%, #7ec8a0 40%, #5bae8a 100%);
    padding: 50rpx 30rpx 40rpx;
    text-align: center;
    border-radius: 0 0 40rpx 40rpx;

    .header-icon {
        font-size: 64rpx;
        margin-bottom: 12rpx;
    }

    .breed-name {
        font-size: 44rpx;
        font-weight: 600;
        color: #fff;
        letter-spacing: 4rpx;
    }

    .breed-type {
        margin-top: 10rpx;
        font-size: 24rpx;
        color: rgba(255,255,255,0.8);
        background: rgba(255,255,255,0.25);
        display: inline-block;
        padding: 4rpx 24rpx;
        border-radius: 20rpx;
    }
}

.tips-body {
    flex: 1;
    display: flex;
    flex-direction: column;
    padding: 30rpx;
    overflow: hidden;
}

.loading-dots {
    display: flex;
    justify-content: center;
    gap: 12rpx;
    margin: 120rpx 0 30rpx;

    .dot {
        width: 16rpx;
        height: 16rpx;
        background: #7ec8a0;
        border-radius: 50%;
        animation: bounce 0.6s infinite alternate;

        &:nth-child(2) { animation-delay: 0.2s; }
        &:nth-child(3) { animation-delay: 0.4s; }
    }
}

@keyframes bounce {
    from { transform: translateY(0); opacity: 0.4; }
    to { transform: translateY(-20rpx); opacity: 1; }
}

.loading-text {
    text-align: center;
    font-size: 28rpx;
    color: #7a9e8a;
}

.empty-state {
    align-items: center;
    justify-content: center;

    .empty-icon {
        font-size: 80rpx;
        margin-bottom: 24rpx;
    }

    .empty-title {
        font-size: 34rpx;
        font-weight: 600;
        color: #3d5a4e;
        margin-bottom: 8rpx;
    }

    .empty-desc {
        font-size: 26rpx;
        color: #8aaa9a;
        margin-bottom: 40rpx;
    }
}

.quick-cards {
    display: flex;
    flex-wrap: wrap;
    gap: 16rpx;
    margin-bottom: 36rpx;

    .quick-card {
        background: #fff;
        border-radius: 20rpx;
        padding: 24rpx 28rpx;
        display: flex;
        align-items: center;
        gap: 12rpx;
        box-shadow: 0 2rpx 12rpx rgba(0,0,0,0.04);

        .card-icon { font-size: 32rpx; }
        .card-text { font-size: 26rpx; color: #5a7a66; }
    }
}

.input-row {
    display: flex;
    align-items: center;
    gap: 16rpx;
    width: 100%;

    .custom-input {
        flex: 1;
        border: 1rpx solid #dce8e0;
        border-radius: 50rpx;
        padding: 20rpx 28rpx;
        font-size: 28rpx;
        background: #fff;
        color: #3d5a4e;
    }

    .btn-send {
        width: 72rpx;
        height: 72rpx;
        border-radius: 50%;
        background: linear-gradient(135deg, #7ec8a0, #5bae8a);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 4rpx 12rpx rgba(94, 174, 138, 0.3);

        .send-icon {
            color: #fff;
            font-size: 32rpx;
            margin-left: 4rpx;
        }
    }
}

.tips-scroll {
    flex: 1;
    margin-bottom: 20rpx;
}

.tips-card {
    background: #fff;
    border-radius: 20rpx;
    padding: 32rpx;
    box-shadow: 0 2rpx 16rpx rgba(0,0,0,0.04);

    .tips-text {
        font-size: 29rpx;
        color: #3d5a4e;
        line-height: 2;
        white-space: pre-wrap;
        word-break: break-word;
    }
}

.result-actions {
    padding-top: 16rpx;
}
</style>
