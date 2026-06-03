package com.huacai.ai.tool;

import com.huacai.ai.config.PetIdentificationConfig;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.*;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;
import dev.langchain4j.agent.tool.Tool;
import dev.langchain4j.agent.tool.P;

import java.util.List;
import java.util.Map;

/**
 * 养宠Tips RAG知识库检索工具
 * Agent可通过此工具检索养宠知识
 */
@Slf4j
@Component
public class PetCareTipsTool {

    private final RestTemplate restTemplate;
    private final PetIdentificationConfig config;

    @Autowired
    public PetCareTipsTool(PetIdentificationConfig config) {
        this.config = config;
        this.restTemplate = new RestTemplate();
    }

    @Tool("搜索指定宠物品种的养护小贴士。传入品种名称和用户关心的问题，返回该品种相关的养护建议。")
    public String searchPetTips(
            @P("宠物品种名称，例如'英国短毛猫'、'柴犬'") String breed,
            @P("用户想了解的具体问题，例如'毛发怎么护理'、'日常喂养注意什么'，如果用户没有具体问题则传空字符串") String question) {

        log.info("Agent调用Tips检索: breed={}, question={}", breed, question);

        try {
            String url = config.getPythonServiceUrl() + "/tips/search";

            Map<String, String> requestBody = Map.of(
                    "breed", breed,
                    "query", question != null ? question : ""
            );

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            HttpEntity<Map<String, String>> entity = new HttpEntity<>(requestBody, headers);

            ResponseEntity<Map> response = restTemplate.exchange(url, HttpMethod.POST, entity, Map.class);

            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                Map<String, Object> body = response.getBody();
                List<Map<String, Object>> tips = (List<Map<String, Object>>) body.get("tips");

                if (tips == null || tips.isEmpty()) {
                    return "未找到" + breed + "的养护小贴士，请尝试使用更通用的品种名称。";
                }

                StringBuilder sb = new StringBuilder();
                sb.append("以下是").append(breed).append("的养护小贴士：\n\n");
                for (int i = 0; i < tips.size(); i++) {
                    Map<String, Object> tip = tips.get(i);
                    sb.append(i + 1).append(". 【").append(tip.get("category")).append("】");
                    sb.append(tip.get("tip")).append("\n");
                }
                return sb.toString();
            }

            return "养护小贴士服务暂时不可用，请稍后重试。";
        } catch (Exception e) {
            log.error("Tips检索失败: {}", e.getMessage());
            return "养护小贴士检索失败: " + e.getMessage();
        }
    }
}
