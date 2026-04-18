# project1_yolo_obstacle | YOLO 自动驾驶障碍物检测

面向自动驾驶场景的 YOLO 障碍物检测系统，支持多模型集成与自动化论文报告生成。

## 功能特性

- YOLOv8 / YOLOv9 障碍物检测训练
- 多模型权重集成（WBF / NMS）
- 检测结果可视化与分析
- 自动生成实验报告（Word 格式）

## 快速开始

```bash
pip install ultralytics torch

# 训练
yolo train model=yolov8n.yaml data=obstacle.yaml epochs=100

# 推理
yolo predict model=best.pt source=test_images/

# 生成报告
python generate_thesis_doc.py --results results/
```

## 目录结构

```
project1_yolo_obstacle/
├── results/               # 检测结果
├── generate_thesis_doc.py # 报告生成脚本
└── yolo*.pt               # 训练权重（未上传）
```
