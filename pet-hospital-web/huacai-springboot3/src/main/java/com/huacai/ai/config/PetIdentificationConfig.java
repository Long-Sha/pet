package com.huacai.ai.config;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

/**
 * 宠物识别服务配置
 */
@Data
@Component
@ConfigurationProperties(prefix = "pet.identification")
public class PetIdentificationConfig {
    /**
     * Python FastAPI服务地址
     */
    private String pythonServiceUrl = "http://localhost:8000";

    /**
     * 连接超时时间（毫秒）
     */
    private int connectTimeout = 10000;

    /**
     * 读取超时时间（毫秒）
     */
    private int readTimeout = 30000;

    /**
     * 最大文件大小（字节）
     */
    private long maxFileSize = 10 * 1024 * 1024; // 10MB

    /**
     * 允许的文件类型
     */
    private String[] allowedFileTypes = {"image/jpeg", "image/jpg", "image/png", "image/webp"};

    /**
     * 是否启用宠物识别服务
     */
    private boolean enabled = true;

    /**
     * 是否保存识别记录到数据库
     */
    private boolean saveRecords = true;
}