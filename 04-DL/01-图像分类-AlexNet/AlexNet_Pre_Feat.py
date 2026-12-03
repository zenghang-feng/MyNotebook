"""
猫狗图像分类器 - 基于预训练 AlexNet
数据集结构要求：
    data/
        train/
            abnormal/    (猫图片)
            normal/    (狗图片)
        val/
            abnormal/
            normal/
训练过程中会绘制损失和准确率曲线
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader
import os
import time
import copy
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix

# ==================== 配置参数 ====================
data_dir = 'data'  # 数据集根目录（请修改为你的路径）
batch_size = 32
num_epochs = 10
learning_rate = 0.001
num_workers = 4              # 数据加载线程数，根据 CPU 核心调整
save_plot = True             # 是否保存训练曲线图
plot_filename = 'training_curves.png'

device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
print(f"使用设备: {device}")

# ==================== 数据预处理 ====================
data_transforms = {
    'train': transforms.Compose([
        transforms.RandomResizedCrop(224),
        transforms.RandomHorizontalFlip(),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ]),
    'val': transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ]),
}

# 加载数据集
image_datasets = {
    x: datasets.ImageFolder(os.path.join(data_dir, x), data_transforms[x])
    for x in ['train', 'val']
}
dataloaders = {
    x: DataLoader(image_datasets[x], batch_size=batch_size, shuffle=True,
                  num_workers=num_workers)
    for x in ['train', 'val']
}
dataset_sizes = {x: len(image_datasets[x]) for x in ['train', 'val']}
class_names = image_datasets['train'].classes
print(f"类别: {class_names}")

# ==================== 加载预训练模型 ====================
model = models.alexnet(pretrained=True)

# 可选：冻结所有卷积层（如果数据量较小）
# for param in model.parameters():
#     param.requires_grad = False

# 替换分类器最后一层（二分类）
num_features = model.classifier[6].in_features
model.classifier[6] = nn.Linear(num_features, len(class_names))
model = model.to(device)

# 损失函数和优化器
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=learning_rate)
scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=7, gamma=0.1)

# ==================== 训练函数（带记录） ====================
def train_model(model, criterion, optimizer, scheduler, num_epochs):
    since = time.time()
    best_model_wts = copy.deepcopy(model.state_dict())
    best_acc = 0.0

    # 用于记录指标
    train_losses = []
    val_losses = []
    train_accs = []
    val_accs = []

    for epoch in range(num_epochs):
        print(f'\nEpoch {epoch+1}/{num_epochs}')
        print('-' * 20)

        for phase in ['train', 'val']:
            if phase == 'train':
                model.train()
            else:
                model.eval()

            running_loss = 0.0
            running_corrects = 0

            for inputs, labels in dataloaders[phase]:
                inputs = inputs.to(device)
                labels = labels.to(device)

                optimizer.zero_grad()

                with torch.set_grad_enabled(phase == 'train'):
                    outputs = model(inputs)
                    _, preds = torch.max(outputs, 1)
                    loss = criterion(outputs, labels)

                    if phase == 'train':
                        loss.backward()
                        optimizer.step()

                running_loss += loss.item() * inputs.size(0)
                running_corrects += torch.sum(preds == labels.data)

            epoch_loss = running_loss / dataset_sizes[phase]
            epoch_acc = running_corrects.double() / dataset_sizes[phase]

            print(f'{phase} Loss: {epoch_loss:.4f} Acc: {epoch_acc:.4f}')

            # 记录指标
            if phase == 'train':
                train_losses.append(epoch_loss)
                train_accs.append(epoch_acc.item())
            else:
                val_losses.append(epoch_loss)
                val_accs.append(epoch_acc.item())

            if phase == 'val' and epoch_acc > best_acc:
                best_acc = epoch_acc
                best_model_wts = copy.deepcopy(model.state_dict())

        scheduler.step()

    time_elapsed = time.time() - since
    print(f'\n训练完成，耗时 {time_elapsed // 60:.0f}m {time_elapsed % 60:.0f}s')
    print(f'最佳验证准确率: {best_acc:.4f}')

    model.load_state_dict(best_model_wts)

    # 返回记录的数据
    return model, train_losses, val_losses, train_accs, val_accs

# ==================== 绘制训练曲线 ====================
def plot_training_curves(train_losses, val_losses, train_accs, val_accs, save=False, filename='training_curves.png'):
    epochs = range(1, len(train_losses) + 1)

    plt.figure(figsize=(12, 4))

    # 损失曲线
    plt.subplot(1, 2, 1)
    plt.plot(epochs, train_losses, 'b-', label='Training Loss')
    plt.plot(epochs, val_losses, 'r-', label='Validation Loss')
    plt.xlabel('Epochs')
    plt.ylabel('Loss')
    plt.title('Training and Validation Loss')
    plt.legend()
    plt.grid(True)

    # 准确率曲线
    plt.subplot(1, 2, 2)
    plt.plot(epochs, train_accs, 'b-', label='Training Accuracy')
    plt.plot(epochs, val_accs, 'r-', label='Validation Accuracy')
    plt.xlabel('Epochs')
    plt.ylabel('Accuracy')
    plt.title('Training and Validation Accuracy')
    plt.legend()
    plt.grid(True)

    plt.tight_layout()
    if save:
        plt.savefig(filename, dpi=150)
        print(f"训练曲线已保存为 {filename}")
    plt.show()

# ==================== 评估函数 ====================
def evaluate_model(model, dataloader):
    model.eval()
    y_true = []
    y_pred = []
    with torch.no_grad():
        for inputs, labels in dataloader:
            inputs = inputs.to(device)
            outputs = model(inputs)
            _, preds = torch.max(outputs, 1)
            y_true.extend(labels.cpu().numpy())
            y_pred.extend(preds.cpu().numpy())
    print("\n分类报告:")
    print(classification_report(y_true, y_pred, target_names=class_names))
    print("混淆矩阵:")
    print(confusion_matrix(y_true, y_pred))

# ==================== 主程序 ====================
if __name__ == '__main__':
    # 开始训练
    model, train_losses, val_losses, train_accs, val_accs = train_model(
        model, criterion, optimizer, scheduler, num_epochs
    )

    # 保存模型
    torch.save(model.state_dict(), 'abnormal_normal_alexnet.pth')
    print("\n模型已保存为 abnormal_normal_alexnet.pth")

    # 绘制训练曲线
    plot_training_curves(train_losses, val_losses, train_accs, val_accs,
                         save=save_plot, filename=plot_filename)

    # 在验证集上评估
    evaluate_model(model, dataloaders['val'])