import os
import torch
from torch.utils.data import Dataset
from PIL import Image
from torchvision import transforms


class PetDataset(Dataset):
    def __init__(self, root_dir, annotation_file, transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.samples = []
        self.class_to_idx = {}
        self._build_index(annotation_file)

    def _build_index(self, annotation_file):
        idx = 0
        class_map = {}
        with open(annotation_file, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                if len(parts) < 4:
                    continue
                img_name = parts[0]
                class_id = int(parts[1])
                if class_id not in class_map:
                    class_map[class_id] = idx
                    self.class_to_idx[idx] = class_id
                    idx += 1
                label = class_map[class_id]
                img_path = os.path.join(self.root_dir, f"{img_name}.jpg")
                if os.path.exists(img_path):
                    self.samples.append((img_path, label))

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        img_path, label = self.samples[idx]
        image = Image.open(img_path).convert('RGB')
        if self.transform:
            image = self.transform(image)
        return image, label

    def get_class_count(self):
        return len(self.class_to_idx)


def get_transforms(is_train=True):
    if is_train:
        return transforms.Compose([
            transforms.RandomResizedCrop(224),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
            transforms.RandomRotation(15),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std=[0.229, 0.224, 0.225])
        ])
    else:
        return transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std=[0.229, 0.224, 0.225])
        ])


def build_data_loaders(images_dir, annotations_dir, batch_size=32, num_workers=4):
    train_transform = get_transforms(is_train=True)
    test_transform = get_transforms(is_train=False)

    train_dataset = PetDataset(
        root_dir=images_dir,
        annotation_file=os.path.join(annotations_dir, 'trainval.txt'),
        transform=train_transform
    )

    test_dataset = PetDataset(
        root_dir=images_dir,
        annotation_file=os.path.join(annotations_dir, 'test.txt'),
        transform=test_transform
    )

    train_loader = torch.utils.data.DataLoader(
        train_dataset, batch_size=batch_size, shuffle=True, num_workers=num_workers
    )

    test_loader = torch.utils.data.DataLoader(
        test_dataset, batch_size=batch_size, shuffle=False, num_workers=num_workers
    )

    return train_loader, test_loader, train_dataset.get_class_count()
