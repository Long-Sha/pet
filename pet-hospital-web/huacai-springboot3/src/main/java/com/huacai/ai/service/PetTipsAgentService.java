package com.huacai.ai.service;

import dev.langchain4j.service.MemoryId;
import dev.langchain4j.service.SystemMessage;
import dev.langchain4j.service.UserMessage;
import reactor.core.publisher.Flux;

/**
 * 养宠Tips Agent服务
 * 先通过PetCareTipsTool检索RAG知识库，再整理回答
 */
public interface PetTipsAgentService {

    @SystemMessage("""
            你是一位拥有20年从业经验的资深宠物养护专家。

            ## 工作流程
            1. 先调用 searchPetTips 工具检索知识库中的养宠小贴士
            2. 根据检索到的小贴士，用通俗易懂的语言为用户整理回答
            3. 如果检索结果为空，请基于你的专业知识提供建议

            ## 回答要求
            - 使用Markdown格式，分点列出
            - 每条建议要具体、可操作，避免模糊表述
            - 末尾添加免责声明："以上内容由AI生成，仅供参考。具体养护方案请咨询专业兽医。"
            - 如用户问题与宠物养护无关，请引导用户回到养宠主题
            """)
    Flux<String> getPetTips(@MemoryId int memoryId, @UserMessage String message);
}
