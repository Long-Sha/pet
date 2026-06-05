<template>
    <view class="container">
        <!-- 顶部导航栏 - 固定 -->
        <view class="navbar">
            <view class="location">
                <text class="iconfont icon-code"/>
                <text class="location-text">丫丫宠物医院</text>
            </view>
        </view>

        <!-- 可滚动内容区域 -->
        <scroll-view class="scroll-content" scroll-y>
            <!-- 轮播图区域 -->
            <view class="swiper-section">
                <swiper class="swiper" indicator-dots autoplay interval="5000" duration="1000" circular>
                    <swiper-item v-for="banner in bannerList" :key="banner.bannerId">
                        <image :src="baseUrl + banner.image" mode="aspectFill" class="banner-image"/>
                    </swiper-item>
                </swiper>
            </view>

            <!-- 快捷服务区域 -->
            <view class="services-section">
                <view class="section-title">
                    <text>快捷服务</text>
                </view>
                <view class="services-grid">
                    <view class="service-item" @click="goToService('reservation')">
                        <view class="service-icon bg-blue">
                            <text class="iconfont icon-zaixianyuyue"/>
                        </view>
                        <text class="service-text">在线预约</text>
                    </view>
                    <view class="service-item" @click="goToService('vaccine')">
                        <view class="service-icon bg-red">
                            <text class="iconfont icon-law_"/>
                        </view>
                        <text class="service-text">疫苗接种</text>
                    </view>
                    <view class="service-item" @click="goToService('knowledge')">
                        <view class="service-icon bg-cyan">
                            <text class="iconfont icon-chongwuziliao"/>
                        </view>
                        <text class="service-text">养宠知识</text>
                    </view>
                    <view class="service-item" @click="goToService('chat')">
                        <view class="service-icon bg-pink">
                            <text class="iconfont icon-chongwuquan-"/>
                        </view>
                        <text class="service-text">AI问诊</text>
                    </view>
                </view>
            </view>

            <!-- 医院介绍区域 -->
            <view class="hospital-section">
                <view class="section-title">
                    <text>医院介绍</text>
                </view>
                <view class="hospital-info">
                    <view class="hospital-details">
                        <text class="hospital-desc">
                            丫丫宠物医院是一家专业的宠物医疗机构，拥有先进的诊疗设备和经验丰富的兽医团队。
                            我们提供全面的宠物医疗服务，包括常规体检、疫苗接种、外科手术、美容护理等。
                            医院秉承"关爱宠物，服务至上"的理念，为每一位宠物主人提供最优质的服务。
                        </text>
                        <view class="hospital-stats">
                            <view class="stat-item">
                                <text class="stat-number">10+</text>
                                <text class="stat-label">专业医师</text>
                            </view>
                            <view class="stat-item">
                                <text class="stat-number">8</text>
                                <text class="stat-label">诊疗科室</text>
                            </view>
                            <view class="stat-item">
                                <text class="stat-number">5000+</text>
                                <text class="stat-label">服务宠物</text>
                            </view>
                        </view>
                    </view>
                </view>
            </view>

            <!-- 底部安全距离 -->
            <view style="height: 40rpx;"></view>
        </scroll-view>
    </view>
</template>

<script setup>
import {ref} from 'vue'
import {onShow} from "@dcloudio/uni-app";
import {listBanner} from "@/pages/api/hospital/banner";
import config from '@/config'

const baseUrl = config.baseUrl

const bannerQuery = ref({
    pageNum: 1,
    pageSize: 10,
})

const bannerList = ref([])

onShow(() => {
    listBanner(bannerQuery.value).then(res => {
        bannerList.value = res.rows
    })
})

const goToService = (service) => {
    uni.navigateTo({
        url: `/pages/${service}/index`
    })
}
</script>

<style scoped>
page {
    background-color: #f5f6fa;
    height: 100%;
}

.container {
    display: flex;
    flex-direction: column;
    height: 100%;
    background-color: #f5f6fa;
}

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20rpx 30rpx;
    background-color: #fff;
    flex-shrink: 0;
}

.location {
    display: flex;
    align-items: center;
}

.location-text {
    margin-left: 10rpx;
    font-size: 28rpx;
}

.scroll-content {
    flex: 1;
    overflow: hidden;
}

.swiper-section {
    padding: 0 30rpx 20rpx;
}

.swiper {
    height: 350rpx;
    border-radius: 20rpx;
    overflow: hidden;
}

.banner-image {
    width: 100%;
    height: 100%;
}

.section-title {
    font-size: 32rpx;
    font-weight: bold;
    padding: 20rpx 30rpx 10rpx;
}

.services-section {
    background-color: #fff;
    margin-bottom: 20rpx;
}

.services-grid {
    display: flex;
    flex-wrap: wrap;
    padding: 0 20rpx;
}

.service-item {
    width: 25%;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 20rpx 0;
}

.service-icon {
    width: 80rpx;
    height: 80rpx;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 10rpx;
    color: #fff;
    font-size: 36rpx;
}

.service-text {
    font-size: 24rpx;
}

.bg-blue { background-color: #409EFF; }
.bg-red { background-color: #F56C6C; }
.bg-cyan { background-color: #00B5AD; }
.bg-pink { background-color: #F56292; }

.hospital-section {
    background-color: #fff;
    margin-bottom: 20rpx;
}

.hospital-info {
    padding: 0 30rpx 20rpx;
}

.hospital-desc {
    font-size: 26rpx;
    color: #666;
    line-height: 1.5;
    display: block;
    margin-bottom: 20rpx;
}

.hospital-stats {
    display: flex;
    justify-content: space-around;
    text-align: center;
}

.stat-number {
    display: block;
    font-size: 36rpx;
    font-weight: bold;
    color: #409EFF;
}

.stat-label {
    font-size: 24rpx;
    color: #999;
}
</style>
