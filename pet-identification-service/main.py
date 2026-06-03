from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
from typing import List, Dict, Any
import io
from PIL import Image
import numpy as np

from model import PetIdentificationModel
from rag_service import get_rag
from tips_agent import get_agent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="宠物识别服务",
              description="基于AI的宠物品种识别服务",
              version="1.0.0")

# Add CORS middleware to allow cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize model
model = PetIdentificationModel()

@app.get("/")
async def root():
    return {"message": "宠物识别服务正在运行", "status": "健康"}

@app.get("/health")
async def health_check():
    return {"status": "健康", "model_loaded": model.is_loaded()}

@app.post("/identify", response_model=Dict[str, Any])
async def identify_pet(file: UploadFile = File(...)):
    """
    从上传的图片中识别宠物品种。

    参数:
        file: 图片文件 (JPEG, PNG 等)

    返回:
        包含识别结果的JSON，包括品种、置信度和附加信息
    """
    try:
        # Validate file type
        content_type = file.content_type
        if content_type not in ["image/jpeg", "image/jpg", "image/png", "image/webp"]:
            raise HTTPException(status_code=400, detail="只允许上传图片文件 (JPEG, PNG, WebP)")

        # Read image file
        contents = await file.read()
        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="文件为空")

        # Convert to PIL Image
        image = Image.open(io.BytesIO(contents)).convert("RGB")

        # Perform identification
        result = model.predict(image)

        logger.info(f"识别完成: {result.get('breed', '未知品种')}，置信度 {result.get('confidence', 0)}")

        return JSONResponse(content=result)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"宠物识别过程中发生错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器内部错误: {str(e)}")

@app.post("/identify/batch", response_model=List[Dict[str, Any]])
async def identify_pets_batch(files: List[UploadFile] = File(...)):
    """
    从多张图片中批量识别宠物品种。

    参数:
        files: 图片文件列表

    返回:
        每张图片的识别结果列表
    """
    results = []
    for file in files:
        try:
            contents = await file.read()
            image = Image.open(io.BytesIO(contents)).convert("RGB")
            result = model.predict(image)
            result["filename"] = file.filename
            results.append(result)
        except Exception as e:
            results.append({
                "filename": file.filename,
                "error": str(e),
                "breed": "未知品种",
                "confidence": 0.0
            })

    return results


@app.post("/tips/search")
async def search_tips(request: Dict[str, Any]):
    """
    检索养宠Tips
    """
    try:
        breed = request.get("breed", "")
        query = request.get("query", "")
        if not breed:
            raise HTTPException(status_code=400, detail="品种名不能为空")
        rag = get_rag()
        results = rag.search(breed=breed, query=query)
        return JSONResponse(content={
            "breed": breed, "query": query,
            "count": len(results), "tips": results
        })
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Tips检索失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"检索失败: {str(e)}")


@app.get("/tips/agent-sse")
async def tips_agent_sse(breed: str, question: str = ""):
    """
    Agent SSE流式接口 — RAG检索 + DeepSeek生成养宠小贴士
    由移动端直接调用，无需经过Java
    """
    agent = get_agent()
    return StreamingResponse(
        agent.generate_tips_stream(breed=breed, question=question),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
        }
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)