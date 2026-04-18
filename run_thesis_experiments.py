"""
Comprehensive thesis experiments for YOLO obstacle detection on nuScenes.
Generates figures for:
  - Experiment A: YOLOv5 vs YOLO11 version comparison
  - Experiment B: Robustness under lighting/weather perturbations
  - Experiment C: Confidence threshold sensitivity analysis
  - Experiment D: Detection size distribution (small/medium/large)
  - Experiment E: Dynamic vs static obstacle trajectory-related analysis
"""

import os
import sys
import json
import time
import glob
import numpy as np
import cv2
from pathlib import Path

# Setup paths
PROJECT_DIR = Path(__file__).parent
RESULTS_DIR = PROJECT_DIR / "results"
SAMPLES_DIR = PROJECT_DIR / "nuscenes_samples" / "CAM_FRONT"
RESULTS_DIR.mkdir(exist_ok=True)

# Get all front camera images sorted
all_images = sorted(glob.glob(str(SAMPLES_DIR / "*.jpg")))
print(f"Total front camera images: {len(all_images)}")

from ultralytics import YOLO

# Obstacle class categorization (COCO classes)
DYNAMIC_CLASSES = {
    'person', 'bicycle', 'car', 'motorcycle', 'bus', 'truck',
    'bird', 'cat', 'dog', 'horse', 'sheep', 'cow'
}
STATIC_CLASSES = {
    'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench',
    'backpack', 'umbrella', 'handbag', 'suitcase', 'potted plant'
}

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ============================================================
# Experiment A: YOLOv5 vs YOLO11 Version Comparison
# ============================================================
print("\n" + "="*60)
print("Experiment A: YOLOv5 vs YOLO11 Version Comparison")
print("="*60)

models_to_compare = {
    'YOLOv5n': str(PROJECT_DIR / 'yolov5nu.pt'),
    'YOLOv5s': str(PROJECT_DIR / 'yolov5su.pt'),
    'YOLOv5m': str(PROJECT_DIR / 'yolov5mu.pt'),
    'YOLO11n': str(PROJECT_DIR / 'yolo11n.pt'),
    'YOLO11s': str(PROJECT_DIR / 'yolo11s.pt'),
    'YOLO11m': str(PROJECT_DIR / 'yolo11m.pt'),
}

version_results = {}

for model_name, model_path in models_to_compare.items():
    print(f"\nRunning {model_name}...")
    model = YOLO(model_path)

    total_detections = 0
    total_time = 0.0
    class_counts = {}
    all_confs = []

    for img_path in all_images:
        t0 = time.time()
        results = model(img_path, verbose=False, conf=0.25)
        t1 = time.time()
        total_time += (t1 - t0) * 1000  # ms

        for r in results:
            boxes = r.boxes
            for i in range(len(boxes)):
                cls_id = int(boxes.cls[i])
                cls_name = r.names[cls_id]
                conf = float(boxes.conf[i])
                class_counts[cls_name] = class_counts.get(cls_name, 0) + 1
                all_confs.append(conf)
                total_detections += 1

    avg_time = total_time / len(all_images)
    fps = 1000.0 / avg_time if avg_time > 0 else 0

    # Get model params
    n_params = sum(p.numel() for p in model.model.parameters()) / 1e6

    version_results[model_name] = {
        'params_M': round(n_params, 1),
        'avg_time_ms': round(avg_time, 1),
        'fps': round(fps, 1),
        'total_detections': total_detections,
        'avg_conf': round(np.mean(all_confs), 3) if all_confs else 0,
        'class_counts': class_counts,
    }
    print(f"  {model_name}: {n_params:.1f}M params, {avg_time:.1f}ms, {fps:.1f}FPS, {total_detections} detections")

# Figure A1: Version comparison bar chart (detections + FPS)
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

names = list(version_results.keys())
colors_v5 = ['#FF6B6B', '#FF8E8E', '#FFB1B1']
colors_v11 = ['#4ECDC4', '#6DD5CD', '#8EDDD6']
colors = colors_v5 + colors_v11

# Detection count comparison
det_counts = [version_results[n]['total_detections'] for n in names]
bars = axes[0].bar(names, det_counts, color=colors, edgecolor='black', linewidth=0.5)
axes[0].set_title('Total Detections (81 frames)', fontsize=13, fontweight='bold')
axes[0].set_ylabel('Detection Count')
for bar, val in zip(bars, det_counts):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                 str(val), ha='center', va='bottom', fontsize=10)
axes[0].tick_params(axis='x', rotation=30)

# FPS comparison
fps_vals = [version_results[n]['fps'] for n in names]
bars = axes[1].bar(names, fps_vals, color=colors, edgecolor='black', linewidth=0.5)
axes[1].set_title('Inference Speed (FPS)', fontsize=13, fontweight='bold')
axes[1].set_ylabel('Frames Per Second')
for bar, val in zip(bars, fps_vals):
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                 f'{val}', ha='center', va='bottom', fontsize=10)
axes[1].tick_params(axis='x', rotation=30)

# Params comparison
params_vals = [version_results[n]['params_M'] for n in names]
bars = axes[2].bar(names, params_vals, color=colors, edgecolor='black', linewidth=0.5)
axes[2].set_title('Model Parameters (M)', fontsize=13, fontweight='bold')
axes[2].set_ylabel('Parameters (Millions)')
for bar, val in zip(bars, params_vals):
    axes[2].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                 f'{val}', ha='center', va='bottom', fontsize=10)
axes[2].tick_params(axis='x', rotation=30)

plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'version_comparison_bars.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: version_comparison_bars.png")

# Figure A2: Scatter plot - FPS vs Detections (accuracy-speed tradeoff)
fig, ax = plt.subplots(figsize=(8, 6))
for i, name in enumerate(names):
    r = version_results[name]
    marker = 'o' if 'v5' in name else 's'
    color = '#FF6B6B' if 'v5' in name else '#4ECDC4'
    size = r['params_M'] * 8  # size proportional to params
    ax.scatter(r['fps'], r['total_detections'], s=size, c=color,
               marker=marker, edgecolors='black', linewidth=1, zorder=5, alpha=0.8)
    ax.annotate(name, (r['fps'], r['total_detections']),
                textcoords="offset points", xytext=(8, 5), fontsize=10)

ax.set_xlabel('Inference Speed (FPS)', fontsize=12)
ax.set_ylabel('Total Detections', fontsize=12)
ax.set_title('Speed-Accuracy Tradeoff: YOLOv5 vs YOLO11', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)

# Add legend
from matplotlib.lines import Line2D
legend_elements = [
    Line2D([0], [0], marker='o', color='w', markerfacecolor='#FF6B6B',
           markersize=10, label='YOLOv5', markeredgecolor='black'),
    Line2D([0], [0], marker='s', color='w', markerfacecolor='#4ECDC4',
           markersize=10, label='YOLO11', markeredgecolor='black'),
]
ax.legend(handles=legend_elements, loc='upper right', fontsize=11)
plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'speed_accuracy_tradeoff.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: speed_accuracy_tradeoff.png")

# Figure A3: Side-by-side detection comparison on same image
sample_img_path = all_images[10]  # pick a representative frame
fig, axes = plt.subplots(2, 3, figsize=(18, 12))

for idx, (model_name, model_path) in enumerate(models_to_compare.items()):
    model = YOLO(model_path)
    results = model(sample_img_path, verbose=False, conf=0.25)
    annotated = results[0].plot()
    annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

    row, col = idx // 3, idx % 3
    axes[row][col].imshow(annotated_rgb)
    n_det = len(results[0].boxes)
    axes[row][col].set_title(f'{model_name} ({n_det} detections)', fontsize=13, fontweight='bold')
    axes[row][col].axis('off')

plt.suptitle('Detection Comparison: YOLOv5 vs YOLO11 on Same Frame', fontsize=15, fontweight='bold', y=0.98)
plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'version_detection_comparison.jpg'), dpi=120, bbox_inches='tight')
plt.close()
print("Saved: version_detection_comparison.jpg")


# ============================================================
# Experiment B: Robustness Under Perturbations
# ============================================================
print("\n" + "="*60)
print("Experiment B: Robustness Under Perturbations")
print("="*60)

def apply_brightness(img, factor):
    """Adjust brightness: factor > 1 brighter, < 1 darker"""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * factor, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

def apply_fog(img, intensity=0.5):
    """Simulate fog effect"""
    fog = np.ones_like(img, dtype=np.float32) * 220
    result = cv2.addWeighted(img.astype(np.float32), 1 - intensity, fog, intensity, 0)
    return np.clip(result, 0, 255).astype(np.uint8)

def apply_rain_noise(img, intensity=0.03):
    """Simulate rain/noise"""
    noise = np.random.randn(*img.shape) * 255 * intensity
    result = img.astype(np.float32) + noise
    return np.clip(result, 0, 255).astype(np.uint8)

def apply_low_contrast(img, factor=0.5):
    """Reduce contrast"""
    mean = np.mean(img)
    result = mean + factor * (img.astype(np.float32) - mean)
    return np.clip(result, 0, 255).astype(np.uint8)

# Use YOLO11m as the main model for robustness tests
model = YOLO(str(PROJECT_DIR / 'yolo11m.pt'))

perturbations = {
    'Original': lambda img: img,
    'Low Light (0.3x)': lambda img: apply_brightness(img, 0.3),
    'Bright (2.0x)': lambda img: apply_brightness(img, 2.0),
    'Light Fog': lambda img: apply_fog(img, 0.3),
    'Heavy Fog': lambda img: apply_fog(img, 0.6),
    'Rain/Noise': lambda img: apply_rain_noise(img, 0.05),
    'Low Contrast': lambda img: apply_low_contrast(img, 0.4),
}

# Run on subset of images (20 frames) for each perturbation
test_images = all_images[::4]  # every 4th frame = ~20 images
robustness_results = {}

for pert_name, pert_fn in perturbations.items():
    print(f"  Testing: {pert_name}...")
    total_det = 0
    total_conf = []
    class_counts = {}

    for img_path in test_images:
        img = cv2.imread(img_path)
        perturbed = pert_fn(img)

        # Save temp file for inference
        temp_path = '/tmp/perturbed_temp.jpg'
        cv2.imwrite(temp_path, perturbed)

        results = model(temp_path, verbose=False, conf=0.25)
        for r in results:
            for i in range(len(r.boxes)):
                cls_name = r.names[int(r.boxes.cls[i])]
                conf = float(r.boxes.conf[i])
                class_counts[cls_name] = class_counts.get(cls_name, 0) + 1
                total_conf.append(conf)
                total_det += 1

    robustness_results[pert_name] = {
        'total_detections': total_det,
        'avg_conf': round(np.mean(total_conf), 3) if total_conf else 0,
        'detections_per_frame': round(total_det / len(test_images), 1),
        'class_counts': class_counts,
    }
    print(f"    -> {total_det} detections, avg conf: {robustness_results[pert_name]['avg_conf']}")

# Figure B1: Robustness bar chart
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

pert_names = list(robustness_results.keys())
det_per_frame = [robustness_results[p]['detections_per_frame'] for p in pert_names]
avg_confs = [robustness_results[p]['avg_conf'] for p in pert_names]

# Color: green for original, varying reds for perturbations
bar_colors = ['#2ECC71'] + ['#E74C3C', '#F39C12', '#3498DB', '#1ABC9C', '#9B59B6', '#E67E22']

bars = axes[0].bar(range(len(pert_names)), det_per_frame, color=bar_colors, edgecolor='black', linewidth=0.5)
axes[0].set_xticks(range(len(pert_names)))
axes[0].set_xticklabels(pert_names, rotation=35, ha='right', fontsize=9)
axes[0].set_title('Avg Detections Per Frame Under Perturbations', fontsize=12, fontweight='bold')
axes[0].set_ylabel('Detections / Frame')
for bar, val in zip(bars, det_per_frame):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                 f'{val}', ha='center', va='bottom', fontsize=9)

bars = axes[1].bar(range(len(pert_names)), avg_confs, color=bar_colors, edgecolor='black', linewidth=0.5)
axes[1].set_xticks(range(len(pert_names)))
axes[1].set_xticklabels(pert_names, rotation=35, ha='right', fontsize=9)
axes[1].set_title('Avg Confidence Under Perturbations', fontsize=12, fontweight='bold')
axes[1].set_ylabel('Average Confidence')
for bar, val in zip(bars, avg_confs):
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.002,
                 f'{val:.3f}', ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'robustness_statistics.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: robustness_statistics.png")

# Figure B2: Visual perturbation examples with detections
sample_img = cv2.imread(all_images[5])
fig, axes = plt.subplots(2, 4, figsize=(20, 10))
axes = axes.flatten()

for idx, (pert_name, pert_fn) in enumerate(perturbations.items()):
    if idx >= 7:
        break
    perturbed = pert_fn(sample_img)
    temp_path = '/tmp/perturbed_temp.jpg'
    cv2.imwrite(temp_path, perturbed)
    results = model(temp_path, verbose=False, conf=0.25)
    annotated = results[0].plot()
    annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
    n_det = len(results[0].boxes)
    axes[idx].imshow(annotated_rgb)
    axes[idx].set_title(f'{pert_name}\n({n_det} detections)', fontsize=11, fontweight='bold')
    axes[idx].axis('off')

# Hide the 8th subplot
axes[7].axis('off')

plt.suptitle('YOLO11m Detection Robustness Under Various Conditions', fontsize=15, fontweight='bold', y=0.98)
plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'robustness_visual_comparison.jpg'), dpi=120, bbox_inches='tight')
plt.close()
print("Saved: robustness_visual_comparison.jpg")

# Figure B3: Radar chart of robustness
original_det = robustness_results['Original']['detections_per_frame']
categories = [k for k in pert_names if k != 'Original']
values = [robustness_results[k]['detections_per_frame'] / original_det * 100 for k in categories]
values.append(values[0])  # close the polygon

angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
angles.append(angles[0])

fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
ax.plot(angles, values, 'o-', linewidth=2, color='#E74C3C')
ax.fill(angles, values, alpha=0.25, color='#E74C3C')

# Add 100% reference circle
ref_values = [100] * (len(categories) + 1)
ax.plot(angles, ref_values, '--', linewidth=1, color='#2ECC71', alpha=0.8)

ax.set_xticks(angles[:-1])
ax.set_xticklabels(categories, fontsize=10)
ax.set_ylim(0, 120)
ax.set_title('Detection Rate Retention (%) vs Original\nYOLO11m Robustness Analysis', fontsize=13, fontweight='bold', pad=20)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'robustness_radar.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: robustness_radar.png")


# ============================================================
# Experiment C: Confidence Threshold Sensitivity Analysis
# ============================================================
print("\n" + "="*60)
print("Experiment C: Confidence Threshold Sensitivity")
print("="*60)

model = YOLO(str(PROJECT_DIR / 'yolo11m.pt'))

thresholds = [0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.7, 0.8]
threshold_results = {}

for thresh in thresholds:
    total_det = 0
    dynamic_det = 0
    static_det = 0
    confs = []

    for img_path in all_images:
        results = model(img_path, verbose=False, conf=thresh)
        for r in results:
            for i in range(len(r.boxes)):
                cls_name = r.names[int(r.boxes.cls[i])]
                conf = float(r.boxes.conf[i])
                total_det += 1
                confs.append(conf)
                if cls_name in DYNAMIC_CLASSES:
                    dynamic_det += 1
                elif cls_name in STATIC_CLASSES:
                    static_det += 1

    threshold_results[thresh] = {
        'total': total_det,
        'dynamic': dynamic_det,
        'static': static_det,
        'avg_conf': round(np.mean(confs), 3) if confs else 0,
    }
    print(f"  conf={thresh}: {total_det} total ({dynamic_det} dynamic, {static_det} static)")

# Figure C1: Threshold sensitivity curves
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

threshs = list(threshold_results.keys())
total_dets = [threshold_results[t]['total'] for t in threshs]
dynamic_dets = [threshold_results[t]['dynamic'] for t in threshs]
static_dets = [threshold_results[t]['static'] for t in threshs]

axes[0].plot(threshs, total_dets, 'o-', color='#2C3E50', linewidth=2, markersize=6, label='Total')
axes[0].plot(threshs, dynamic_dets, 's-', color='#E74C3C', linewidth=2, markersize=6, label='Dynamic')
axes[0].plot(threshs, static_dets, '^-', color='#3498DB', linewidth=2, markersize=6, label='Static')
axes[0].set_xlabel('Confidence Threshold', fontsize=12)
axes[0].set_ylabel('Detection Count (81 frames)', fontsize=12)
axes[0].set_title('Detection Count vs Confidence Threshold', fontsize=13, fontweight='bold')
axes[0].legend(fontsize=11)
axes[0].grid(True, alpha=0.3)

# Normalized retention rate
base_total = threshold_results[0.1]['total']
base_dynamic = threshold_results[0.1]['dynamic']
base_static = threshold_results[0.1]['static']

retention_total = [threshold_results[t]['total'] / base_total * 100 for t in threshs]
retention_dynamic = [threshold_results[t]['dynamic'] / max(base_dynamic, 1) * 100 for t in threshs]
retention_static = [threshold_results[t]['static'] / max(base_static, 1) * 100 for t in threshs]

axes[1].plot(threshs, retention_total, 'o-', color='#2C3E50', linewidth=2, markersize=6, label='Total')
axes[1].plot(threshs, retention_dynamic, 's-', color='#E74C3C', linewidth=2, markersize=6, label='Dynamic')
axes[1].plot(threshs, retention_static, '^-', color='#3498DB', linewidth=2, markersize=6, label='Static')
axes[1].axvline(x=0.25, color='gray', linestyle='--', alpha=0.5, label='Default (0.25)')
axes[1].set_xlabel('Confidence Threshold', fontsize=12)
axes[1].set_ylabel('Retention Rate (%)', fontsize=12)
axes[1].set_title('Detection Retention Rate vs Threshold', fontsize=13, fontweight='bold')
axes[1].legend(fontsize=10)
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'confidence_threshold_analysis.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: confidence_threshold_analysis.png")

# Figure C2: Visual threshold comparison
sample_path = all_images[10]
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
display_thresholds = [0.1, 0.2, 0.25, 0.4, 0.6, 0.8]

for idx, thresh in enumerate(display_thresholds):
    results = model(sample_path, verbose=False, conf=thresh)
    annotated = results[0].plot()
    annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
    row, col = idx // 3, idx % 3
    axes[row][col].imshow(annotated_rgb)
    n_det = len(results[0].boxes)
    axes[row][col].set_title(f'conf={thresh} ({n_det} detections)', fontsize=13, fontweight='bold')
    axes[row][col].axis('off')

plt.suptitle('Confidence Threshold Impact on Detection Results (YOLO11m)', fontsize=15, fontweight='bold', y=0.98)
plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'confidence_threshold_visual.jpg'), dpi=120, bbox_inches='tight')
plt.close()
print("Saved: confidence_threshold_visual.jpg")


# ============================================================
# Experiment D: Detection Size Distribution
# ============================================================
print("\n" + "="*60)
print("Experiment D: Detection Size Distribution")
print("="*60)

model = YOLO(str(PROJECT_DIR / 'yolo11m.pt'))

# Collect all bounding box sizes
all_box_data = []

for img_path in all_images:
    img = cv2.imread(img_path)
    h, w = img.shape[:2]
    results = model(img_path, verbose=False, conf=0.25)

    for r in results:
        for i in range(len(r.boxes)):
            box = r.boxes.xyxy[i].cpu().numpy()
            cls_name = r.names[int(r.boxes.cls[i])]
            conf = float(r.boxes.conf[i])
            bw = box[2] - box[0]
            bh = box[3] - box[1]
            area = bw * bh
            rel_area = area / (h * w) * 100  # percentage of image

            # COCO size categories: small < 32x32, medium < 96x96, large >= 96x96
            if bw < 32 or bh < 32:
                size_cat = 'Small'
            elif bw < 96 or bh < 96:
                size_cat = 'Medium'
            else:
                size_cat = 'Large'

            is_dynamic = cls_name in DYNAMIC_CLASSES
            all_box_data.append({
                'class': cls_name,
                'width': bw,
                'height': bh,
                'area': area,
                'rel_area': rel_area,
                'conf': conf,
                'size_cat': size_cat,
                'is_dynamic': is_dynamic,
            })

print(f"Total boxes collected: {len(all_box_data)}")

# Figure D1: Size distribution
fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# Size category counts
size_counts = {}
for d in all_box_data:
    size_counts[d['size_cat']] = size_counts.get(d['size_cat'], 0) + 1

cats = ['Small', 'Medium', 'Large']
counts = [size_counts.get(c, 0) for c in cats]
colors_size = ['#3498DB', '#2ECC71', '#E74C3C']
bars = axes[0][0].bar(cats, counts, color=colors_size, edgecolor='black', linewidth=0.5)
axes[0][0].set_title('Detection Size Distribution', fontsize=13, fontweight='bold')
axes[0][0].set_ylabel('Count')
for bar, val in zip(bars, counts):
    axes[0][0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                     str(val), ha='center', va='bottom', fontsize=11)

# Box area histogram
areas = [d['area'] for d in all_box_data]
axes[0][1].hist(areas, bins=50, color='#9B59B6', edgecolor='black', linewidth=0.5, alpha=0.8)
axes[0][1].set_title('Bounding Box Area Distribution', fontsize=13, fontweight='bold')
axes[0][1].set_xlabel('Box Area (pixels²)')
axes[0][1].set_ylabel('Count')
axes[0][1].set_xlim(0, np.percentile(areas, 95))

# Width vs Height scatter
widths = [d['width'] for d in all_box_data]
heights = [d['height'] for d in all_box_data]
dynamic_mask = [d['is_dynamic'] for d in all_box_data]
static_mask = [not d for d in dynamic_mask]

axes[1][0].scatter([w for w, m in zip(widths, dynamic_mask) if m],
                    [h for h, m in zip(heights, dynamic_mask) if m],
                    alpha=0.3, s=15, c='#E74C3C', label='Dynamic')
axes[1][0].scatter([w for w, m in zip(widths, static_mask) if m],
                    [h for h, m in zip(heights, static_mask) if m],
                    alpha=0.3, s=15, c='#3498DB', label='Static')
axes[1][0].set_xlabel('Box Width (px)', fontsize=11)
axes[1][0].set_ylabel('Box Height (px)', fontsize=11)
axes[1][0].set_title('Box Width vs Height by Obstacle Type', fontsize=13, fontweight='bold')
axes[1][0].legend(fontsize=10)
axes[1][0].grid(True, alpha=0.2)

# Confidence vs area
confs = [d['conf'] for d in all_box_data]
axes[1][1].scatter(areas, confs, alpha=0.2, s=10, c='#2C3E50')
axes[1][1].set_xlabel('Box Area (pixels²)', fontsize=11)
axes[1][1].set_ylabel('Confidence', fontsize=11)
axes[1][1].set_title('Confidence vs Detection Size', fontsize=13, fontweight='bold')
axes[1][1].set_xlim(0, np.percentile(areas, 95))
axes[1][1].grid(True, alpha=0.2)

plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'detection_size_analysis.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: detection_size_analysis.png")

# Figure D2: Per-class size distribution (box plot)
top_classes = ['car', 'person', 'truck', 'motorcycle', 'traffic light', 'bicycle']
class_areas = {c: [] for c in top_classes}
for d in all_box_data:
    if d['class'] in class_areas:
        class_areas[d['class']].append(d['area'])

fig, ax = plt.subplots(figsize=(10, 6))
data_to_plot = [class_areas[c] for c in top_classes if class_areas[c]]
labels_to_plot = [c for c in top_classes if class_areas[c]]

bp = ax.boxplot(data_to_plot, labels=labels_to_plot, patch_artist=True)
box_colors = ['#E74C3C', '#3498DB', '#2ECC71', '#F39C12', '#9B59B6', '#1ABC9C']
for patch, color in zip(bp['boxes'], box_colors[:len(data_to_plot)]):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)

ax.set_title('Bounding Box Area Distribution by Class', fontsize=14, fontweight='bold')
ax.set_ylabel('Box Area (pixels²)', fontsize=12)
ax.set_xlabel('Object Class', fontsize=12)
ax.grid(True, alpha=0.2, axis='y')
plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'class_size_boxplot.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: class_size_boxplot.png")


# ============================================================
# Experiment E: Dynamic vs Static Obstacle Analysis
# ============================================================
print("\n" + "="*60)
print("Experiment E: Dynamic vs Static Obstacle Analysis")
print("="*60)

# Per-frame dynamic/static counts
frame_dynamics = []
frame_statics = []

for img_path in all_images:
    results = model(img_path, verbose=False, conf=0.25)
    dyn = 0
    sta = 0
    for r in results:
        for i in range(len(r.boxes)):
            cls_name = r.names[int(r.boxes.cls[i])]
            if cls_name in DYNAMIC_CLASSES:
                dyn += 1
            elif cls_name in STATIC_CLASSES:
                sta += 1
    frame_dynamics.append(dyn)
    frame_statics.append(sta)

# Figure E1: Stacked area chart - dynamic vs static over frames
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

frames = range(len(all_images))

axes[0][0].fill_between(frames, frame_dynamics, alpha=0.6, color='#E74C3C', label='Dynamic')
axes[0][0].fill_between(frames, frame_statics, alpha=0.6, color='#3498DB', label='Static')
axes[0][0].set_title('Dynamic vs Static Obstacles Per Frame', fontsize=13, fontweight='bold')
axes[0][0].set_xlabel('Frame Index')
axes[0][0].set_ylabel('Detection Count')
axes[0][0].legend(fontsize=11)
axes[0][0].grid(True, alpha=0.2)

# Pie chart: dynamic vs static
total_dyn = sum(frame_dynamics)
total_sta = sum(frame_statics)
total_other = sum(threshold_results[0.25]['total'] - total_dyn - total_sta for _ in [1]) if threshold_results else 0
# recalculate other from all_box_data
total_other = len([d for d in all_box_data if not d['is_dynamic'] and d['class'] not in STATIC_CLASSES])

sizes = [total_dyn, total_sta, total_other]
labels_pie = [f'Dynamic\n({total_dyn})', f'Static\n({total_sta})', f'Other\n({total_other})']
pie_colors = ['#E74C3C', '#3498DB', '#95A5A6']
axes[0][1].pie(sizes, labels=labels_pie, colors=pie_colors, autopct='%1.1f%%',
               startangle=90, textprops={'fontsize': 11})
axes[0][1].set_title('Obstacle Type Distribution', fontsize=13, fontweight='bold')

# Dynamic class breakdown
dyn_class_counts = {}
for d in all_box_data:
    if d['is_dynamic']:
        dyn_class_counts[d['class']] = dyn_class_counts.get(d['class'], 0) + 1
sorted_dyn = sorted(dyn_class_counts.items(), key=lambda x: x[1], reverse=True)
dyn_names = [x[0] for x in sorted_dyn]
dyn_vals = [x[1] for x in sorted_dyn]
dyn_colors = plt.cm.Reds(np.linspace(0.3, 0.8, len(dyn_names)))

bars = axes[1][0].barh(dyn_names, dyn_vals, color=dyn_colors, edgecolor='black', linewidth=0.5)
axes[1][0].set_title('Dynamic Obstacle Breakdown', fontsize=13, fontweight='bold')
axes[1][0].set_xlabel('Count')
for bar, val in zip(bars, dyn_vals):
    axes[1][0].text(bar.get_width() + 2, bar.get_y() + bar.get_height()/2,
                     str(val), ha='left', va='center', fontsize=10)

# Confidence comparison: dynamic vs static
dyn_confs = [d['conf'] for d in all_box_data if d['is_dynamic']]
sta_confs = [d['conf'] for d in all_box_data if d['class'] in STATIC_CLASSES]

axes[1][1].hist(dyn_confs, bins=30, alpha=0.6, color='#E74C3C', label=f'Dynamic (n={len(dyn_confs)})', density=True)
if sta_confs:
    axes[1][1].hist(sta_confs, bins=30, alpha=0.6, color='#3498DB', label=f'Static (n={len(sta_confs)})', density=True)
axes[1][1].set_title('Confidence Distribution: Dynamic vs Static', fontsize=13, fontweight='bold')
axes[1][1].set_xlabel('Confidence')
axes[1][1].set_ylabel('Density')
axes[1][1].legend(fontsize=10)
axes[1][1].grid(True, alpha=0.2)

plt.tight_layout()
plt.savefig(str(RESULTS_DIR / 'dynamic_static_analysis.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: dynamic_static_analysis.png")


# ============================================================
# Save comprehensive experiment summary
# ============================================================
summary = {
    'dataset': 'nuScenes mini-val (CAM_FRONT)',
    'total_frames': len(all_images),
    'experiments': {
        'A_version_comparison': version_results,
        'B_robustness': {k: {kk: vv for kk, vv in v.items() if kk != 'class_counts'}
                        for k, v in robustness_results.items()},
        'C_confidence_threshold': threshold_results,
        'D_size_distribution': {
            'small': size_counts.get('Small', 0),
            'medium': size_counts.get('Medium', 0),
            'large': size_counts.get('Large', 0),
            'total_boxes': len(all_box_data),
        },
        'E_dynamic_static': {
            'total_dynamic': total_dyn,
            'total_static': total_sta,
            'total_other': total_other,
            'dynamic_classes': dyn_class_counts,
        }
    },
    'generated_figures': [
        'version_comparison_bars.png',
        'speed_accuracy_tradeoff.png',
        'version_detection_comparison.jpg',
        'robustness_statistics.png',
        'robustness_visual_comparison.jpg',
        'robustness_radar.png',
        'confidence_threshold_analysis.png',
        'confidence_threshold_visual.jpg',
        'detection_size_analysis.png',
        'class_size_boxplot.png',
        'dynamic_static_analysis.png',
    ]
}

# Remove non-serializable items
for model_name in summary['experiments']['A_version_comparison']:
    if 'class_counts' in summary['experiments']['A_version_comparison'][model_name]:
        pass  # keep class_counts, they're serializable

with open(str(RESULTS_DIR / 'thesis_experiments_summary.json'), 'w') as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

print("\n" + "="*60)
print("ALL EXPERIMENTS COMPLETE!")
print(f"Total figures generated: {len(summary['generated_figures'])}")
print(f"Results saved to: {RESULTS_DIR}")
print("="*60)
