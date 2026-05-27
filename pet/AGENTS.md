# Pet Classification Project

Oxford-IIIT Pet Dataset — 37-class breed classification with ResNet50 transfer learning.

## Commands
```bash
python train.py          # train with ResNet50 pretrained weights, saves best_model.pth + final_model.pth
```
No lint / typecheck / test suite configured.

## Architecture
- **ResNet50** from torchvision with ImageNet pretrained weights (`ResNet50_Weights.IMAGENET1K_V1`)
- Input: RGB 224×224, ImageNet normalization
- Output: 37 classes (Dropout(0.5) + Linear(2048→37))
- `main.py` is a reference 10-class version (single-channel input); **do not modify**

## Training Config (from `train.py`)
| Param | Phase 1 (Frozen) | Phase 2 (Fine-tune) |
|-------|------------------|---------------------|
| Epochs | 15 | 50 |
| Trainable layers | fc only | all layers |
| Optimizer | Adam (lr=1e-4, weight_decay=1e-4) | Adam (lr=1e-5, weight_decay=1e-4) |
| Scheduler | StepLR (step_size=50, gamma=0.1) | StepLR (step_size=30, gamma=0.1) |
| batch_size | 64 | 64 |
| num_workers | 4 | 4 |
| device | CUDA if available, else CPU | CUDA if available, else CPU |

## Data Augmentation
- **Train**: RandomResizedCrop(224), RandomHorizontalFlip(p=0.5), ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2), RandomRotation(15)
- **Test**: Resize(256) → CenterCrop(224)

## Data
- **Train**: `annotations/trainval.txt` (~3680 images)
- **Test**: `annotations/test.txt` (~3669 images)
- **Images**: `images/{name}.jpg`
- Annotation format: `NAME CLASS_ID SPECIES BREED_ID` (space-separated)
- `data_loader.py` remaps original class IDs to 0..N-1 contiguously

## Key Gotchas
- **Requires internet on first run** to download ResNet50 pretrained weights (~100MB)
- `best_model.pth` saved on test accuracy improvement; `final_model.pth` saved after last epoch
- Annotation file class IDs are 1-37 but the dataset remaps them to 0-based indices
- Requires `images/` directory with JPGs present; silently skips missing files
