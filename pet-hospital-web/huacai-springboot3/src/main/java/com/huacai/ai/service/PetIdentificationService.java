package com.huacai.ai.service;

import com.huacai.ai.dto.PetIdentificationResponse;
import org.springframework.web.multipart.MultipartFile;

/**
 * 宠物识别服务接口
 */
public interface PetIdentificationService {

    /**
     * 识别宠物品种
     *
     * @param image 宠物图片文件
     * @return 识别结果
     */
    PetIdentificationResponse identifyPet(MultipartFile image);

    /**
     * 识别宠物品种（带用户ID）
     *
     * @param image 宠物图片文件
     * @param userId 用户ID
     * @return 识别结果
     */
    PetIdentificationResponse identifyPet(MultipartFile image, Long userId);

    /**
     * 批量识别宠物品种
     *
     * @param images 宠物图片文件列表
     * @return 识别结果列表
     */
    java.util.List<PetIdentificationResponse> identifyPets(java.util.List<MultipartFile> images);

    /**
     * 检查宠物识别服务是否可用
     *
     * @return 服务状态
     */
    boolean isServiceAvailable();
}