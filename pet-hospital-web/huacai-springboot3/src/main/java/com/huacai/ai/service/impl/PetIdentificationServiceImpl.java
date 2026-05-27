package com.huacai.ai.service.impl;

import com.huacai.ai.config.PetIdentificationConfig;
import com.huacai.ai.dto.PetIdentificationResponse;
import com.huacai.ai.service.PetIdentificationService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.HttpServerErrorException;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.core.ParameterizedTypeReference;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * 宠物识别服务实现
 */
@Slf4j
@Service
public class PetIdentificationServiceImpl implements PetIdentificationService {

    private final RestTemplate restTemplate;
    private final PetIdentificationConfig config;

    @Autowired
    public PetIdentificationServiceImpl(PetIdentificationConfig config) {
        this.config = config;
        this.restTemplate = new RestTemplate();
        // 设置超时时间
        // 注意：RestTemplate的超时设置需要通过ClientHttpRequestFactory配置
        // 这里为了简化，使用默认配置
    }

    @Override
    public PetIdentificationResponse identifyPet(MultipartFile image) {
        return identifyPet(image, null);
    }

    @Override
    public PetIdentificationResponse identifyPet(MultipartFile image, Long userId) {
        try {
            // 验证文件
            validateImageFile(image);

            // 调用Python服务
            Map<String, Object> pythonResult = callPythonIdentificationService(image);

            // 转换结果
            return convertPythonResultToResponse(pythonResult, image.getOriginalFilename());

        } catch (IllegalArgumentException e) {
            log.error("图片验证失败: {}", e.getMessage());
            return PetIdentificationResponse.badRequest(e.getMessage());
        } catch (HttpClientErrorException e) {
            log.error("调用Python服务客户端错误: {} - {}", e.getStatusCode(), e.getResponseBodyAsString());
            return PetIdentificationResponse.error("宠物识别服务请求错误: " + e.getStatusCode());
        } catch (HttpServerErrorException e) {
            log.error("调用Python服务服务器错误: {} - {}", e.getStatusCode(), e.getResponseBodyAsString());
            return PetIdentificationResponse.error("宠物识别服务内部错误: " + e.getStatusCode());
        } catch (ResourceAccessException e) {
            log.error("连接Python服务失败: {}", e.getMessage());
            return PetIdentificationResponse.error("无法连接到宠物识别服务，请检查服务是否运行");
        } catch (Exception e) {
            log.error("宠物识别失败: {}", e.getMessage(), e);
            return PetIdentificationResponse.error("宠物识别失败: " + e.getMessage());
        }
    }

    @Override
    public List<PetIdentificationResponse> identifyPets(List<MultipartFile> images) {
        List<PetIdentificationResponse> responses = new ArrayList<>();
        for (MultipartFile image : images) {
            responses.add(identifyPet(image));
        }
        return responses;
    }

    @Override
    public boolean isServiceAvailable() {
        try {
            String healthUrl = config.getPythonServiceUrl() + "/health";
            ResponseEntity<Map<String, Object>> response = restTemplate.exchange(
                healthUrl,
                HttpMethod.GET,
                null,
                new org.springframework.core.ParameterizedTypeReference<Map<String, Object>>() {}
            );
            return response.getStatusCode() == HttpStatus.OK &&
                   "healthy".equals(response.getBody().get("status"));
        } catch (Exception e) {
            log.warn("宠物识别服务健康检查失败: {}", e.getMessage());
            return false;
        }
    }

    /**
     * 验证图片文件
     */
    private void validateImageFile(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new IllegalArgumentException("图片文件不能为空");
        }

        if (file.getSize() > config.getMaxFileSize()) {
            throw new IllegalArgumentException("图片文件大小不能超过 " + (config.getMaxFileSize() / (1024 * 1024)) + "MB");
        }

        String contentType = file.getContentType();
        boolean allowed = false;
        for (String allowedType : config.getAllowedFileTypes()) {
            if (allowedType.equalsIgnoreCase(contentType)) {
                allowed = true;
                break;
            }
        }

        if (!allowed) {
            throw new IllegalArgumentException("不支持的文件类型，仅支持: " + String.join(", ", config.getAllowedFileTypes()));
        }
    }

    /**
     * 调用Python识别服务
     */
    private Map<String, Object> callPythonIdentificationService(MultipartFile image) throws Exception {
        String url = config.getPythonServiceUrl() + "/identify";

        // 准备请求体
        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        ByteArrayResource resource = new ByteArrayResource(image.getBytes()) {
            @Override
            public String getFilename() {
                return image.getOriginalFilename();
            }
        };
        body.add("file", resource);

        // 设置请求头
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);

        // 发送请求
        log.info("调用宠物识别服务: {}", url);
        long startTime = System.currentTimeMillis();
        ResponseEntity<Map<String, Object>> response = restTemplate.exchange(
            url,
            HttpMethod.POST,
            requestEntity,
            new ParameterizedTypeReference<Map<String, Object>>() {}
        );
        long endTime = System.currentTimeMillis();

        log.info("宠物识别服务响应时间: {}ms, 状态码: {}", (endTime - startTime), response.getStatusCode());

        if (response.getStatusCode() != HttpStatus.OK) {
            throw new RuntimeException("宠物识别服务返回错误状态: " + response.getStatusCode());
        }

        return response.getBody();
    }

    /**
     * 转换Python服务结果到响应DTO
     */
    @SuppressWarnings("unchecked")
    private PetIdentificationResponse convertPythonResultToResponse(Map<String, Object> pythonResult, String originalFilename) {
        PetIdentificationResponse.PetIdentificationData data = new PetIdentificationResponse.PetIdentificationData();

        // 从Python结果中提取数据
        data.setBreed((String) pythonResult.get("breed"));
        data.setConfidence(((Number) pythonResult.get("confidence")).doubleValue());
        data.setPetType((String) pythonResult.get("pet_type"));
        data.setOriginalFilename(originalFilename);
        data.setModelVersion((String) pythonResult.get("model_version"));

        // 处理处理时间
        if (pythonResult.containsKey("processing_time_ms")) {
            data.setProcessingTimeMs(((Number) pythonResult.get("processing_time_ms")).longValue());
        }

        // 处理备选品种
        if (pythonResult.containsKey("alternative_breeds")) {
            List<Map<String, Object>> altBreeds = (List<Map<String, Object>>) pythonResult.get("alternative_breeds");
            List<PetIdentificationResponse.BreedPrediction> predictions = new ArrayList<>();
            for (Map<String, Object> altBreed : altBreeds) {
                PetIdentificationResponse.BreedPrediction prediction = new PetIdentificationResponse.BreedPrediction();
                prediction.setBreed((String) altBreed.get("breed"));
                prediction.setConfidence(((Number) altBreed.get("confidence")).doubleValue());
                predictions.add(prediction);
            }
            data.setAlternativeBreeds(predictions);
        }

        // 处理额外信息
        if (pythonResult.containsKey("additional_info")) {
            data.setAdditionalInfo((Map<String, Object>) pythonResult.get("additional_info"));
        }

        return PetIdentificationResponse.success(data);
    }
}