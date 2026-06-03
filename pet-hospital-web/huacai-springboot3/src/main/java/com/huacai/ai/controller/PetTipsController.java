package com.huacai.ai.controller;

import com.huacai.ai.config.PetIdentificationConfig;
import jakarta.annotation.Resource;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * 养宠小贴士控制器（代理Python Agent SSE）
 */
@Slf4j
@RestController
@RequestMapping("/ai/tips")
public class PetTipsController {

    @Resource
    private PetIdentificationConfig config;

    private final ExecutorService executor = Executors.newCachedThreadPool();

    @GetMapping("/sse")
    public SseEmitter getPetTips(
            @RequestParam String breed,
            @RequestParam(defaultValue = "") String question) {

        SseEmitter emitter = new SseEmitter(120000L); // 120秒超时

        executor.execute(() -> {
            HttpURLConnection conn = null;
            try {
                String urlStr = config.getPythonServiceUrl()
                        + "/tips/agent-sse?breed=" + java.net.URLEncoder.encode(breed, "UTF-8")
                        + "&question=" + java.net.URLEncoder.encode(question, "UTF-8");

                log.info("代理Python SSE: {}", urlStr);

                URL url = new URL(urlStr);
                conn = (HttpURLConnection) url.openConnection();
                conn.setConnectTimeout(10000);
                conn.setReadTimeout(120000);

                try (BufferedReader reader = new BufferedReader(
                        new InputStreamReader(conn.getInputStream(), "UTF-8"))) {
                    String line;
                    StringBuilder content = new StringBuilder();
                    while ((line = reader.readLine()) != null) {
                        if (line.startsWith("data: ")) {
                            String data = line.substring(6);
                            if ("[DONE]".equals(data)) {
                                break;
                            }
                            content.append(data);
                            emitter.send(SseEmitter.event().data(data));
                        }
                    }
                }
                emitter.complete();

            } catch (Exception e) {
                log.error("SSE代理错误: {}", e.getMessage());
                try {
                    emitter.send(SseEmitter.event().data("养护小贴士服务暂时不可用，请稍后重试。"));
                    emitter.complete();
                } catch (Exception ex) {
                    emitter.completeWithError(ex);
                }
            } finally {
                if (conn != null) {
                    conn.disconnect();
                }
            }
        });

        return emitter;
    }
}
