<template>
    <view class="container">
        <!-- 聊天消息区域 -->
        <scroll-view
          class="chat-container"
          scroll-y
          :scroll-top="scrollTop"
          scroll-with-animation
        >
            <view class="message-list">
                <!-- 欢迎消息 -->
                <view v-if="messages.length === 0" class="welcome-message">
                    <view class="welcome-icon">🐾</view>
                    <text class="welcome-title">您好！我是AI宠物问诊助手</text>
                    <text class="welcome-desc">我可以为您的宠物提供初步的健康咨询和症状分析</text>
                </view>

                <!-- 聊天消息 -->
                <view
                  v-for="(message, index) in messages"
                  :key="index"
                  :class="['message', message.type === 'user' ? 'user-message' : 'ai-message']"
                >
                    <view class="message-avatar">
                        <view v-if="message.type === 'user'" class="avatar user-avatar">👤</view>
                        <view v-else class="avatar ai-avatar">🐶</view>
                    </view>
                    <view class="message-content-wrapper">
                        <view class="message-content">
                            <text class="message-text">{{ message.content }}</text>
                            <view v-if="message.type === 'ai' && isLoading && index === messages.length - 1"
                                  class="typing-indicator">
                                <text>AI正在输入</text>
                                <view class="typing-dots">
                                    <view class="typing-dot"></view>
                                    <view class="typing-dot"></view>
                                    <view class="typing-dot"></view>
                                </view>
                            </view>
                        </view>
                        <text class="message-time">{{ message.time }}</text>
                    </view>
                </view>
                <!-- 底部占位，防止最后一条消息被输入框遮挡 -->
                <view style="height: 20rpx;"></view>
            </view>
        </scroll-view>

        <!-- 输入区域 - 固定在底部 -->
        <view class="input-container">
            <view class="input-wrapper">
                <input
                  v-model="inputMessage"
                  :maxlength="500"
                  placeholder="请描述宠物的症状或健康问题..."
                  :disabled="isLoading"
                  @confirm="sendMessage"
                  class="custom-input"
                />
                <button
                  @click="sendMessage"
                  :disabled="isLoading || !inputMessage.trim()"
                  class="send-button"
                  :class="{ 'disabled': isLoading || !inputMessage.trim() }"
                >
                    <text v-if="!isLoading">发送</text>
                    <view v-else class="loading-spinner"></view>
                </button>
            </view>
        </view>
    </view>
</template>

<script setup>
import {ref, nextTick} from 'vue'
import {sseChat} from "@/pages/api/hospital/chat";

const inputMessage = ref('')
const messages = ref([])
const isLoading = ref(false)
const scrollTop = ref(0)
const streamingText = ref('')
const eventSource = ref(null)

const sendMessage = async () => {
    if (!inputMessage.value.trim() || isLoading.value) return

    messages.value.push({
        type: 'user',
        content: inputMessage.value,
        time: getCurrentTime()
    })

    const messageToSend = inputMessage.value
    inputMessage.value = ''

    scrollToBottom()

    try {
        isLoading.value = true
        streamingText.value = ''

        messages.value.push({
            type: 'ai',
            content: '',
            time: getCurrentTime()
        })

        const memoryId = Date.now() % 1000000
        const es = await sseChat(memoryId, messageToSend)
        eventSource.value = es

        eventSource.value.onmessage = (event) => {
            if (event.data === '[DONE]') {
                eventSource.value.close()
                isLoading.value = false
                const last = messages.value[messages.value.length - 1]
                if (last && last.type === 'ai') last.time = getCurrentTime()
                scrollToBottom()
                streamingText.value = ''
                return
            }
            if (event.data) {
                streamingText.value += event.data
                const last = messages.value[messages.value.length - 1]
                if (last && last.type === 'ai') last.content = streamingText.value
                scrollToBottom()
            }
        }

        eventSource.value.onerror = () => {
            if (eventSource.value) eventSource.value.close()
            isLoading.value = false
            const last = messages.value[messages.value.length - 1]
            if (last && last.type === 'ai' && !last.content) {
                last.content = '抱歉，服务暂时不可用，请稍后再试。'
                last.time = getCurrentTime()
            }
            scrollToBottom()
            streamingText.value = ''
        }

    } catch (error) {
        isLoading.value = false
        messages.value.push({
            type: 'ai',
            content: '抱歉，发送失败，请检查网络后重试。',
            time: getCurrentTime()
        })
        scrollToBottom()
        streamingText.value = ''
    }
}

const scrollToBottom = () => {
    nextTick(() => { scrollTop.value = 99999 })
}

const getCurrentTime = () => {
    const now = new Date()
    return `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`
}
</script>

<style scoped>
page {
    background: #f5f6fa;
    height: 100%;
}

.container {
    display: flex;
    flex-direction: column;
    height: 100%;
    background: #f5f6fa;
}

.chat-container {
    flex: 1;
    padding: 20rpx;
    padding-bottom: 120rpx;
}

.message-list {
    display: flex;
    flex-direction: column;
}

.welcome-message {
    text-align: center;
    padding: 120rpx 60rpx;
    color: #495057;
}

.welcome-icon {
    font-size: 100rpx;
    margin-bottom: 40rpx;
}

.welcome-title {
    font-size: 36rpx;
    font-weight: bold;
    display: block;
    margin-bottom: 24rpx;
    color: #333;
}

.welcome-desc {
    font-size: 28rpx;
    display: block;
    line-height: 1.6;
    color: #888;
    max-width: 500rpx;
    margin: 0 auto;
}

.message {
    display: flex;
    margin-bottom: 40rpx;
    animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(20rpx); }
    to { opacity: 1; transform: translateY(0); }
}

.message-avatar {
    margin: 0 20rpx;
    flex-shrink: 0;
}

.avatar {
    width: 80rpx;
    height: 80rpx;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 36rpx;
    box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.1);
}

.user-avatar {
    background: linear-gradient(135deg, #3498db, #2980b9);
}

.ai-avatar {
    background: linear-gradient(135deg, #27ae60, #2ecc71);
}

.user-message {
    flex-direction: row-reverse;
}

.message-content-wrapper {
    max-width: 70%;
}

.message-content {
    padding: 24rpx 32rpx;
    border-radius: 32rpx;
    position: relative;
    box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.08);
}

.user-message .message-content {
    background: linear-gradient(135deg, #3498db, #2980b9);
    color: #fff;
    border-bottom-right-radius: 8rpx;
}

.ai-message .message-content {
    background: #fff;
    color: #495057;
    border-bottom-left-radius: 8rpx;
    border: 2rpx solid #eef0f5;
}

.message-text {
    line-height: 1.8;
    font-size: 28rpx;
    white-space: pre-wrap;
    word-wrap: break-word;
}

.message-time {
    font-size: 22rpx;
    color: #adb5bd;
    margin-top: 12rpx;
    display: block;
}

.user-message .message-time { text-align: right; }

.typing-indicator {
    display: flex;
    align-items: center;
    margin-top: 16rpx;
    font-size: 24rpx;
    color: #888;
}

.typing-dots {
    display: flex;
    margin-left: 16rpx;
}

.typing-dot {
    width: 12rpx;
    height: 12rpx;
    border-radius: 50%;
    background-color: #888;
    margin: 0 4rpx;
    animation: typing 1.4s infinite ease-in-out;
}

.typing-dot:nth-child(1) { animation-delay: -0.32s; }
.typing-dot:nth-child(2) { animation-delay: -0.16s; }

@keyframes typing {
    0%, 80%, 100% { transform: scale(0.8); opacity: 0.5; }
    40% { transform: scale(1); opacity: 1; }
}

.input-container {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: #fff;
    border-top: 2rpx solid #e8e8e8;
    padding: 16rpx 20rpx;
    padding-bottom: calc(16rpx + env(safe-area-inset-bottom));
    z-index: 100;
}

.input-wrapper {
    display: flex;
    flex-direction: row;
    align-items: center;
    border: 2rpx solid #e8e8e8;
    border-radius: 40rpx;
    background: #f8f9fa;
    padding: 6rpx 6rpx 6rpx 24rpx;
}

.custom-input {
    flex: 1;
    background: transparent;
    font-size: 28rpx;
    height: 68rpx;
    line-height: 68rpx;
}

.send-button {
    background: linear-gradient(135deg, #27ae60, #2ecc71);
    color: #fff;
    border-radius: 34rpx;
    padding: 0 32rpx;
    font-size: 26rpx;
    font-weight: 600;
    border: none;
    box-shadow: 0 4rpx 16rpx rgba(39, 174, 96, 0.3);
    min-width: 120rpx;
    height: 68rpx;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    line-height: 1;
}

.send-button:active:not(.disabled) {
    transform: translateY(2rpx);
    box-shadow: 0 2rpx 8rpx rgba(39, 174, 96, 0.3);
}

.send-button.disabled {
    background: #bdc3c7;
    box-shadow: none;
}

.loading-spinner {
    width: 32rpx;
    height: 32rpx;
    border: 4rpx solid transparent;
    border-top: 4rpx solid #fff;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
</style>
