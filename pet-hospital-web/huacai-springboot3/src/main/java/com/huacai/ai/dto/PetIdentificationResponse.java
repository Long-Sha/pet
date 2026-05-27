package com.huacai.ai.dto;

import lombok.Data;
import java.util.List;
import java.util.Map;

/**
 * 宠物识别响应DTO
 */
@Data
public class PetIdentificationResponse {
    /**
     * 识别结果状态码
     */
    private Integer code;

    /**
     * 状态消息
     */
    private String msg;

    /**
     * 识别结果数据
     */
    private PetIdentificationData data;

    /**
     * 宠物识别数据
     */
    @Data
    public static class PetIdentificationData {
        /**
         * 识别出的宠物品种
         */
        private String breed;

        /**
         * 识别置信度（0-1）
         */
        private Double confidence;

        /**
         * 其他可能的品种（按置信度排序）
         */
        private List<BreedPrediction> alternativeBreeds;

        /**
         * 宠物类型（猫、狗等）
         */
        private String petType;

        /**
         * 识别耗时（毫秒）
         */
        private Long processingTimeMs;

        /**
         * 原始图片文件名
         */
        private String originalFilename;

        /**
         * 识别模型版本
         */
        private String modelVersion;

        /**
         * 额外信息
         */
        private Map<String, Object> additionalInfo;
    }

    /**
     * 品种预测
     */
    @Data
    public static class BreedPrediction {
        /**
         * 品种名称
         */
        private String breed;

        /**
         * 置信度
         */
        private Double confidence;
    }

    /**
     * 创建成功响应
     */
    public static PetIdentificationResponse success(PetIdentificationData data) {
        PetIdentificationResponse response = new PetIdentificationResponse();
        response.setCode(200);
        response.setMsg("识别成功");
        response.setData(data);
        return response;
    }

    /**
     * 创建失败响应
     */
    public static PetIdentificationResponse error(String message) {
        PetIdentificationResponse response = new PetIdentificationResponse();
        response.setCode(500);
        response.setMsg(message);
        return response;
    }

    /**
     * 创建参数错误响应
     */
    public static PetIdentificationResponse badRequest(String message) {
        PetIdentificationResponse response = new PetIdentificationResponse();
        response.setCode(400);
        response.setMsg(message);
        return response;
    }
}