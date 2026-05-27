package com.huacai.ai.dto;

import lombok.Data;
import org.springframework.web.multipart.MultipartFile;

/**
 * 宠物识别请求DTO
 */
@Data
public class PetIdentificationRequest {
    /**
     * 上传的图片文件
     */
    private MultipartFile image;

    /**
     * 用户ID（可选）
     */
    private Long userId;

    /**
     * 是否需要保存识别记录（默认true）
     */
    private Boolean saveRecord = true;
}