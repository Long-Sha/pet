"""
宠物识别模型模块
加载训练好的 ResNet50 模型进行真实推理
"""

import logging
import os
import time
from typing import Dict, List, Any

import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image

logger = logging.getLogger(__name__)

# 模型输出索引 → (英文名, 中文名, 类型)
# 顺序与 data_loader.py 中 class_map 的构建顺序一致
BREED_MAPPING: List[tuple] = [
    ("Abyssinian",            "阿比西尼亚猫",   "猫"),
    ("american_bulldog",      "美国斗牛犬",     "狗"),
    ("american_pit_bull_terrier", "美国比特犬", "狗"),
    ("basset_hound",          "巴吉度猎犬",     "狗"),
    ("beagle",                "比格犬",         "狗"),
    ("Bengal",                "孟加拉豹猫",     "猫"),
    ("Birman",                "伯曼猫",         "猫"),
    ("Bombay",                "孟买猫",         "猫"),
    ("boxer",                 "拳师犬",         "狗"),
    ("British_Shorthair",     "英国短毛猫",     "猫"),
    ("chihuahua",             "吉娃娃",         "狗"),
    ("Egyptian_Mau",          "埃及猫",         "猫"),
    ("english_cocker_spaniel","英国可卡犬",     "狗"),
    ("english_setter",        "英国塞特犬",     "狗"),
    ("german_shorthaired",    "德国短毛指示犬", "狗"),
    ("great_pyrenees",        "大白熊犬",       "狗"),
    ("havanese",              "哈瓦那犬",       "狗"),
    ("japanese_chin",         "日本狆",         "狗"),
    ("keeshond",              "荷兰毛狮犬",     "狗"),
    ("leonberger",            "莱昂贝格犬",     "狗"),
    ("Maine_Coon",            "缅因猫",         "猫"),
    ("miniature_pinscher",    "迷你品犬",       "狗"),
    ("newfoundland",          "纽芬兰犬",       "狗"),
    ("Persian",               "波斯猫",         "猫"),
    ("pomeranian",            "博美犬",         "狗"),
    ("pug",                   "巴哥犬",         "狗"),
    ("Ragdoll",               "布偶猫",         "猫"),
    ("Russian_Blue",          "俄罗斯蓝猫",     "猫"),
    ("saint_bernard",         "圣伯纳犬",       "狗"),
    ("samoyed",               "萨摩耶犬",       "狗"),
    ("scottish_terrier",      "苏格兰梗",       "狗"),
    ("shiba_inu",             "柴犬",           "狗"),
    ("Siamese",               "暹罗猫",         "猫"),
    ("Sphynx",                "斯芬克斯猫",     "猫"),
    ("staffordshire_bull_terrier", "斯塔福德郡斗牛梗", "狗"),
    ("wheaten_terrier",       "软毛麦色梗",     "狗"),
    ("yorkshire_terrier",     "约克夏梗",       "狗"),
]

NUM_CLASSES = len(BREED_MAPPING)  # 37


def _build_resnet(num_classes: int) -> nn.Module:
    """构建与训练时一致的 ResNet50 结构"""
    net = models.resnet50(weights=None)
    num_features = net.fc.in_features
    net.fc = nn.Sequential(
        nn.Dropout(0.5),
        nn.Linear(num_features, num_classes)
    )
    return net


class PetIdentificationModel:
    """宠物识别模型类"""

    def __init__(self, model_path: str = None):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        logger.info(f"使用设备: {self.device}")

        # 模型文件路径
        if model_path is None:
            # 默认从环境变量读取，否则在同级目录寻找
            model_path = os.environ.get(
                'MODEL_PATH',
                os.path.join(os.path.dirname(__file__), 'best_model.pth')
            )

        self.model_path = model_path
        self.model_version = "1.0.0-resnet50"

        # 构建模型结构并加载权重
        self.model = _build_resnet(NUM_CLASSES)
        self._load_weights(model_path)

        # 推理时使用的图像预处理（与训练时测试集 transform 一致）
        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

        self.model.eval()

    def _load_weights(self, model_path: str):
        """加载模型权重"""
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"模型文件不存在: {model_path}\n"
                f"请将 best_model.pth 放到服务目录，或设置环境变量 MODEL_PATH"
            )

        logger.info(f"正在加载模型: {model_path}")
        state_dict = torch.load(model_path, map_location=self.device, weights_only=True)
        self.model.load_state_dict(state_dict)
        self.model.to(self.device)
        logger.info(f"模型加载完成，版本: {self.model_version}")

    def is_loaded(self) -> bool:
        return True

    def predict(self, image: Image.Image) -> Dict[str, Any]:
        start_time = time.time()

        if image.mode != 'RGB':
            image = image.convert('RGB')

        # 预处理 + 推理
        input_tensor = self.transform(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            output = self.model(input_tensor)
            probabilities = torch.softmax(output, dim=1).squeeze()

        # 取 top-4 预测
        topk_probs, topk_indices = torch.topk(probabilities, min(4, NUM_CLASSES))

        # 主预测
        main_idx = topk_indices[0].item()
        main_conf = topk_probs[0].item()
        main_en, main_cn, pet_type = BREED_MAPPING[main_idx]

        # 备选品种
        alternatives = []
        for i in range(1, len(topk_indices)):
            idx = topk_indices[i].item()
            en_name, cn_name, _ = BREED_MAPPING[idx]
            alternatives.append({
                "breed": cn_name,
                "breed_en": en_name,
                "confidence": round(topk_probs[i].item(), 4)
            })

        processing_time_ms = int((time.time() - start_time) * 1000)

        result = {
            "breed": main_cn,
            "breed_en": main_en,
            "confidence": round(main_conf, 4),
            "pet_type": pet_type,
            "processing_time_ms": processing_time_ms,
            "model_version": self.model_version,
            "alternative_breeds": alternatives,
            "additional_info": {
                "image_size": f"{image.width}x{image.height}",
                "color_mode": image.mode,
                "device": str(self.device)
            }
        }

        logger.debug(f"识别结果: {main_cn} ({main_conf:.2%}), 耗时: {processing_time_ms}ms")
        return result

    def predict_batch(self, images: List[Image.Image]) -> List[Dict[str, Any]]:
        results = []
        for i, image in enumerate(images):
            try:
                results.append(self.predict(image))
            except Exception as e:
                logger.error(f"第{i+1}张图片识别失败: {e}")
                results.append({
                    "breed": "未知",
                    "confidence": 0.0,
                    "pet_type": "未知",
                    "error": str(e)
                })
        return results
