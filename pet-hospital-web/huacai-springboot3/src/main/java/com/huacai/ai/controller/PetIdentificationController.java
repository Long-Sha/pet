package com.huacai.ai.controller;

import com.huacai.ai.dto.PetIdentificationResponse;
import com.huacai.ai.service.PetIdentificationService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;

/**
 * 宠物识别控制器
 */
@Slf4j
@RestController
@RequestMapping("/ai/pet")
public class PetIdentificationController {

    private final PetIdentificationService petIdentificationService;

    @Autowired
    public PetIdentificationController(PetIdentificationService petIdentificationService) {
        this.petIdentificationService = petIdentificationService;
    }

    /**
     * 宠物品种识别（单个图片）
     */
    @PostMapping("/identify")
    public ResponseEntity<PetIdentificationResponse> identifyPet(
            @RequestParam("image") MultipartFile image,
            @RequestParam(value = "userId", required = false) Long userId) {
        log.info("收到宠物识别请求，文件名: {}, 大小: {}字节, 用户ID: {}",
                image.getOriginalFilename(), image.getSize(), userId);

        PetIdentificationResponse response = petIdentificationService.identifyPet(image, userId);
        return ResponseEntity.ok(response);
    }

    /**
     * 宠物品种识别（批量图片）
     */
    @PostMapping("/identify/batch")
    public ResponseEntity<List<PetIdentificationResponse>> identifyPetsBatch(
            @RequestParam("images") List<MultipartFile> images) {
        log.info("收到批量宠物识别请求，图片数量: {}", images.size());

        List<PetIdentificationResponse> responses = petIdentificationService.identifyPets(images);
        return ResponseEntity.ok(responses);
    }

    /**
     * 宠物识别服务健康检查
     */
    @GetMapping("/health")
    public ResponseEntity<?> healthCheck() {
        boolean isAvailable = petIdentificationService.isServiceAvailable();
        if (isAvailable) {
            return ResponseEntity.ok().body("Pet identification service is available");
        } else {
            return ResponseEntity.status(503).body("Pet identification service is unavailable");
        }
    }

    /**
     * 宠物识别服务信息
     */
    @GetMapping("/info")
    public ResponseEntity<?> serviceInfo() {
        return ResponseEntity.ok().body("Pet Identification Service - Version 1.0.0");
    }
}