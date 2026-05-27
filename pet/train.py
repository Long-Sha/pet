import torch
from torch import nn
import os
from torchvision import models

from data_loader import build_data_loaders


def build_resnet(num_classes=37):
    net = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V1)
    num_features = net.fc.in_features
    net.fc = nn.Sequential(
        nn.Dropout(0.5),
        nn.Linear(num_features, num_classes)
    )
    return net


def evaluate_accuracy(net, data_iter, device):
    net.eval()
    acc_sum, n = 0, 0
    with torch.no_grad():
        for X, y in data_iter:
            X, y = X.to(device), y.to(device)
            acc_sum += (net(X).argmax(dim=1) == y).sum().item()
            n += y.size(0)
    return acc_sum / n


def train_epoch(net, train_iter, loss, optimizer, device):
    net.train()
    total_loss, n, correct = 0, 0, 0
    for X, y in train_iter:
        X, y = X.to(device), y.to(device)
        optimizer.zero_grad()
        y_hat = net(X)
        l = loss(y_hat, y)
        l.backward()
        optimizer.step()
        total_loss += l.item() * y.size(0)
        correct += (y_hat.argmax(dim=1) == y).sum().item()
        n += y.size(0)
    return total_loss / n, correct / n


def train():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")

    images_dir = 'images'
    annotations_dir = 'annotations'
    batch_size = 64
    num_epochs_freeze = 15
    num_epochs_finetune = 50

    print("Loading data...")
    train_iter, test_iter, num_classes = build_data_loaders(
        images_dir, annotations_dir, batch_size=batch_size, num_workers=4
    )
    print(f"Number of classes: {num_classes}")
    print(f"Training samples: {len(train_iter.dataset)}")
    print(f"Test samples: {len(test_iter.dataset)}")

    net = build_resnet(num_classes=num_classes).to(device)
    loss = nn.CrossEntropyLoss()
    best_acc = 0.0

    # ===== 阶段1：冻结主干，只训练分类器 =====
    print("\n=== Phase 1: Training classifier only (frozen backbone) ===")
    for param in net.parameters():
        param.requires_grad = False
    for param in net.fc.parameters():
        param.requires_grad = True

    optimizer = torch.optim.Adam(
        filter(lambda p: p.requires_grad, net.parameters()),
        lr=1e-4, weight_decay=1e-4
    )
    scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=15, gamma=0.1)

    for epoch in range(num_epochs_freeze):
        train_loss, train_acc = train_epoch(net, train_iter, loss, optimizer, device)
        test_acc = evaluate_accuracy(net, test_iter, device)
        scheduler.step()

        print(f"Epoch {epoch+1}/{num_epochs_freeze}: "
              f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}, "
              f"Test Acc: {test_acc:.4f}")

        if test_acc > best_acc:
            best_acc = test_acc
            torch.save(net.state_dict(), 'best_model.pth')

    # ===== 阶段2：解冻全部层，小学习率微调 =====
    print("\n=== Phase 2: Fine-tuning all layers ===")

    # 加载阶段1的最佳权重
    if os.path.exists('best_model.pth'):
        net.load_state_dict(torch.load('best_model.pth', weights_only=True))
        print("Loaded best_model.pth for fine-tuning")

    for param in net.parameters():
        param.requires_grad = True

    optimizer = torch.optim.Adam(net.parameters(), lr=1e-5, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=30, gamma=0.1)

    for epoch in range(num_epochs_finetune):
        train_loss, train_acc = train_epoch(net, train_iter, loss, optimizer, device)
        test_acc = evaluate_accuracy(net, test_iter, device)
        scheduler.step()

        print(f"Epoch {epoch+1}/{num_epochs_finetune}: "
              f"Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.4f}, "
              f"Test Acc: {test_acc:.4f}")

        if test_acc > best_acc:
            best_acc = test_acc
            torch.save(net.state_dict(), 'best_model.pth')

    print(f"\nTraining completed. Best test accuracy: {best_acc:.4f}")
    torch.save(net.state_dict(), 'final_model.pth')


if __name__ == '__main__':
    train()
