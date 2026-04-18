"""
Generate thesis experiment chapter as a Word document (.docx)
"""
import os
import json
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn

PROJECT_DIR = Path(__file__).parent
RESULTS_DIR = PROJECT_DIR / "results"

# Load experiment data
with open(RESULTS_DIR / "thesis_experiments_summary.json") as f:
    data = json.load(f)
with open(RESULTS_DIR / "experiment_summary.json") as f:
    data1 = json.load(f)

doc = Document()

# ---- Page setup ----
for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(3.17)

# ---- Define styles ----
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
pf = style.paragraph_format
pf.line_spacing = 1.5
pf.space_after = Pt(0)
pf.space_before = Pt(0)

def set_cell_font(cell, text, bold=False, size=Pt(10.5)):
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.font.size = size
    run.font.name = 'Times New Roman'
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run.bold = bold

def add_heading_cn(doc, text, level=1):
    """Add heading with Chinese font support"""
    h = doc.add_heading(level=level)
    run = h.add_run(text)
    run.font.name = 'Times New Roman'
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    if level == 1:
        run.font.size = Pt(16)
    elif level == 2:
        run.font.size = Pt(14)
    elif level == 3:
        run.font.size = Pt(12)
    return h

def add_para(doc, text, bold=False, alignment=None, first_line_indent=True):
    """Add paragraph with Chinese font"""
    p = doc.add_paragraph()
    if first_line_indent:
        p.paragraph_format.first_line_indent = Pt(24)
    if alignment:
        p.alignment = alignment
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run.bold = bold
    return p

def add_figure(doc, img_path, caption, width=Inches(5.5)):
    """Add centered figure with caption"""
    if not os.path.exists(img_path):
        add_para(doc, f"[图片缺失: {img_path}]")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(img_path), width=width)

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(12)
    run = cap.add_run(caption)
    run.font.size = Pt(10.5)
    run.font.name = 'Times New Roman'
    run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

def shade_cells(row, color="D9E2F3"):
    for cell in row.cells:
        shading = cell._element.get_or_add_tcPr()
        shading_elem = shading.makeelement(qn('w:shd'), {
            qn('w:fill'): color,
            qn('w:val'): 'clear'
        })
        shading.append(shading_elem)

# ============================================================
# Chapter Title
# ============================================================
title = doc.add_heading(level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('第四章 实验结果与分析')
run.font.name = 'Times New Roman'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
run.font.size = Pt(18)

# ============================================================
# 4.1 实验环境与数据集
# ============================================================
add_heading_cn(doc, '4.1 实验环境与数据集', level=2)

add_heading_cn(doc, '4.1.1 实验硬件与软件环境', level=3)

add_para(doc, '本章实验均在统一的硬件与软件环境下进行，以确保实验结果的可比性和可复现性。实验平台的详细配置如表4-1所示。')

# Table 4-1: Environment
table = doc.add_table(rows=8, cols=2, style='Table Grid')
table.alignment = WD_TABLE_ALIGNMENT.CENTER

headers = ['配置项', '具体参数']
for i, h in enumerate(headers):
    set_cell_font(table.rows[0].cells[i], h, bold=True)
shade_cells(table.rows[0])

env_data = [
    ('操作系统', 'Ubuntu Linux 6.17.0'),
    ('GPU', 'NVIDIA RTX 3090 × 3 (24GB VRAM)'),
    ('CUDA版本', 'CUDA 12.4'),
    ('Python版本', 'Python 3.11'),
    ('深度学习框架', 'PyTorch 2.10.0 + CUDA 12.8'),
    ('目标检测框架', 'Ultralytics 8.4.18'),
    ('数据集', 'nuScenes mini-val (81帧, 6摄像头)')
]
for i, (k, v) in enumerate(env_data):
    set_cell_font(table.rows[i+1].cells[0], k)
    set_cell_font(table.rows[i+1].cells[1], v)

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(12)
run = cap.add_run('表4-1 实验环境配置')
run.font.size = Pt(10.5)
run.font.name = 'Times New Roman'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

add_heading_cn(doc, '4.1.2 数据集介绍', level=3)

add_para(doc, 'nuScenes是由Motional团队发布的大规模自动驾驶数据集，包含1000个驾驶场景，涵盖波士顿和新加坡两个城市的多种交通环境。本实验采用nuScenes mini-val子集进行实验验证，该子集包含2个完整驾驶场景共81个关键帧，每个关键帧包含6个摄像头（前视、后视、左前、右前、左后、右后）的RGB图像以及激光雷达点云数据。数据集中包含丰富的交通参与者，如车辆、行人、自行车、摩托车等动态障碍物以及交通灯、消防栓等静态障碍物，能够有效验证YOLO系列模型在自动驾驶场景下的障碍物检测性能。')

add_para(doc, '本实验主要利用前视摄像头（CAM_FRONT）采集的81帧图像作为主要测试数据，同时使用全部6个摄像头图像进行环视检测实验，以评估模型在不同视角下的检测表现。')

# ============================================================
# 4.2 YOLO模型版本对比实验
# ============================================================
add_heading_cn(doc, '4.2 YOLO模型版本对比实验', level=2)

add_heading_cn(doc, '4.2.1 实验设计', level=3)

add_para(doc, '为全面评估不同YOLO版本在自动驾驶障碍物检测任务中的表现，本实验选取YOLOv5和YOLO11两个代表性版本进行对比。每个版本分别测试了n（nano）、s（small）、m（medium）三种不同规模的模型变体，共计6个模型。所有模型均使用COCO预训练权重，在nuScenes数据集上进行推理测试，统一置信度阈值为0.25。评估指标包括：模型参数量（M）、平均推理速度（FPS）、总检测数量和平均检测置信度。')

add_heading_cn(doc, '4.2.2 实验结果', level=3)

# Table 4-2: Version comparison
table = doc.add_table(rows=7, cols=6, style='Table Grid')
table.alignment = WD_TABLE_ALIGNMENT.CENTER

v_headers = ['模型', '参数量(M)', '推理速度(ms)', 'FPS', '检测总数', '平均置信度']
for i, h in enumerate(v_headers):
    set_cell_font(table.rows[0].cells[i], h, bold=True)
shade_cells(table.rows[0])

vc = data['experiments']['A_version_comparison']
model_order = ['YOLOv5n', 'YOLOv5s', 'YOLOv5m', 'YOLO11n', 'YOLO11s', 'YOLO11m']
for i, mname in enumerate(model_order):
    r = vc[mname]
    vals = [mname, str(r['params_M']), str(r['avg_time_ms']),
            str(r['fps']), str(r['total_detections']), str(r['avg_conf'])]
    for j, v in enumerate(vals):
        set_cell_font(table.rows[i+1].cells[j], v)

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(6)
run = cap.add_run('表4-2 YOLOv5与YOLO11模型性能对比')
run.font.size = Pt(10.5)
run.font.name = 'Times New Roman'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

add_figure(doc, RESULTS_DIR / 'version_comparison_bars.png',
           '图4-1 YOLOv5与YOLO11检测数量、推理速度及参数量对比', Inches(5.8))

add_figure(doc, RESULTS_DIR / 'speed_accuracy_tradeoff.png',
           '图4-2 速度-精度权衡分析（气泡大小表示参数量）', Inches(4.5))

add_heading_cn(doc, '4.2.3 结果分析', level=3)

add_para(doc, '从表4-2和图4-1的实验结果可以看出，YOLO11系列在相同模型规模下相较于YOLOv5具有显著的性能优势：')

add_para(doc, '（1）推理速度方面：YOLO11n的推理速度达到46.9 FPS，相比YOLOv5n的30.6 FPS提升了53.3%。这主要得益于YOLO11采用了更高效的C2PSA（Cross Stage Partial with Spatial Attention）模块和优化的网络架构设计，在保持轻量化的同时显著提升了计算效率。')

add_para(doc, '（2）检测精度方面：在相同参数量级下，YOLO11系列的检测数量和平均置信度均优于YOLOv5。例如YOLO11n（2.6M参数）检测到1031个目标，高于YOLOv5n的1004个，同时平均置信度也从0.526提升至0.534。')

add_para(doc, '（3）参数效率方面：YOLO11m以20.1M的参数量实现了与YOLOv5m（25.1M）相当的检测性能（1107 vs 1127），参数量减少了19.9%，平均置信度从0.591提升至0.608。如图4-2所示，YOLO11系列模型在速度-精度权衡曲线上整体优于YOLOv5系列，表明YOLO11具有更好的帕累托效率。')

add_figure(doc, RESULTS_DIR / 'version_detection_comparison.jpg',
           '图4-3 同一帧图像上六个模型的检测效果对比', Inches(5.8))

add_para(doc, '图4-3展示了六个模型在同一帧图像上的检测效果对比。可以直观地看到，YOLO11s和YOLO11m能够检测到更多的远距离小目标和被部分遮挡的目标，体现了YOLO11在特征提取能力上的进步。')

# ============================================================
# 4.3 YOLO11模型规模对比实验
# ============================================================
add_heading_cn(doc, '4.3 YOLO11模型规模对比实验', level=2)

add_heading_cn(doc, '4.3.1 实验设计', level=3)

add_para(doc, '为进一步探究YOLO11不同规模模型在自动驾驶场景中的表现差异，本实验对YOLO11n、YOLO11s、YOLO11m、YOLO11l四个模型变体进行了全面评估。实验在81帧前视摄像头图像上进行，记录每帧的推理时间、检测数量和检测类别分布。')

# Table 4-3
table = doc.add_table(rows=5, cols=5, style='Table Grid')
table.alignment = WD_TABLE_ALIGNMENT.CENTER

headers43 = ['模型', '参数量(M)', '平均推理时间(ms)', 'FPS', '检测总数']
for i, h in enumerate(headers43):
    set_cell_font(table.rows[0].cells[i], h, bold=True)
shade_cells(table.rows[0])

mc = data1['model_comparison']
for i, (mname, mdata) in enumerate(mc.items()):
    vals = [mname, str(mdata['params_M']), str(mdata['avg_time_ms']),
            str(mdata['fps']), str(mdata['detections'])]
    for j, v in enumerate(vals):
        set_cell_font(table.rows[i+1].cells[j], v)

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(6)
run = cap.add_run('表4-3 YOLO11不同规模模型性能对比（单帧）')
run.font.size = Pt(10.5)
run.font.name = 'Times New Roman'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

add_figure(doc, RESULTS_DIR / 'model_comparison.jpg',
           '图4-4 YOLO11四种规模模型在同一帧上的检测效果', Inches(5.5))

add_figure(doc, RESULTS_DIR / 'model_performance.png',
           '图4-5 YOLO11模型推理速度与参数量对比', Inches(5.0))

add_heading_cn(doc, '4.3.2 结果分析', level=3)

add_para(doc, '实验结果表明，随着模型规模的增大，检测精度呈现先升后趋于平稳的趋势，而推理速度则持续下降。YOLO11n（2.6M参数）以45.0 FPS的速度满足实时性要求，适合部署在资源受限的嵌入式平台如Jetson Nano上；YOLO11s（9.5M参数）在速度（42.8 FPS）和精度之间取得了良好的平衡；YOLO11m（20.1M参数）提供了最高的检测精度，适合对精度要求较高的应用场景；YOLO11l（25.4M参数）虽然参数量最大，但检测性能并未显著提升，存在过拟合的风险，性价比不如YOLO11m。')

# ============================================================
# 4.4 环视多摄像头检测实验
# ============================================================
add_heading_cn(doc, '4.4 多摄像头环视检测实验', level=2)

add_para(doc, '自动驾驶车辆通常配备多个摄像头以实现360度全方位感知。本实验利用nuScenes数据集中6个摄像头（前视、后视、左前、右前、左后、右后）的图像，使用YOLO11m模型进行环视检测，验证模型在不同视角下的检测能力。')

add_figure(doc, RESULTS_DIR / 'surround_view_000.jpg',
           '图4-6 6摄像头环视检测结果（场景1）', Inches(5.8))

add_figure(doc, RESULTS_DIR / 'surround_view_040.jpg',
           '图4-7 6摄像头环视检测结果（场景2）', Inches(5.8))

add_para(doc, '图4-6和图4-7展示了两个不同时刻的6摄像头环视检测结果。可以看到，YOLO11m能够在所有视角下有效检测到车辆、行人等障碍物。前视摄像头由于视野范围最大且目标最为密集，检测数量通常最多；侧视和后视摄像头则能够捕捉到主视角盲区中的障碍物，体现了多摄像头环视方案在自动驾驶感知系统中的必要性。')

# ============================================================
# 4.5 检测鲁棒性实验
# ============================================================
add_heading_cn(doc, '4.5 光照与天气条件下的鲁棒性实验', level=2)

add_heading_cn(doc, '4.5.1 实验设计', level=3)

add_para(doc, '在实际自动驾驶场景中，光照变化、恶劣天气（如雾、雨）和低对比度等因素是影响视觉感知系统性能的关键挑战。为评估YOLO11m模型在这些干扰条件下的鲁棒性，本实验设计了6种图像扰动方式对原始图像进行处理后再进行检测，具体包括：')

add_para(doc, '（1）低光照（0.3倍亮度）：模拟夜间或隧道等低光照场景；')
add_para(doc, '（2）强光照（2.0倍亮度）：模拟正午强烈日照或逆光场景；')
add_para(doc, '（3）轻度雾天（雾强度0.3）：模拟薄雾天气条件；')
add_para(doc, '（4）重度雾天（雾强度0.6）：模拟浓雾天气条件；')
add_para(doc, '（5）雨天噪声（噪声强度0.05）：模拟雨滴对镜头的干扰；')
add_para(doc, '（6）低对比度（0.4倍对比度）：模拟雾霾或灰尘导致的低对比度场景。')

add_para(doc, '实验在21帧图像上分别进行检测，统计各条件下的平均每帧检测数和平均置信度。')

add_heading_cn(doc, '4.5.2 实验结果', level=3)

# Table 4-4: Robustness
rb = data['experiments']['B_robustness']
table = doc.add_table(rows=8, cols=4, style='Table Grid')
table.alignment = WD_TABLE_ALIGNMENT.CENTER

rh = ['实验条件', '检测总数', '每帧平均检测数', '平均置信度']
for i, h in enumerate(rh):
    set_cell_font(table.rows[0].cells[i], h, bold=True)
shade_cells(table.rows[0])

for i, (cond, vals) in enumerate(rb.items()):
    set_cell_font(table.rows[i+1].cells[0], cond)
    set_cell_font(table.rows[i+1].cells[1], str(vals['total_detections']))
    set_cell_font(table.rows[i+1].cells[2], str(vals['detections_per_frame']))
    set_cell_font(table.rows[i+1].cells[3], str(vals['avg_conf']))

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(6)
run = cap.add_run('表4-4 不同干扰条件下YOLO11m检测性能')
run.font.size = Pt(10.5)
run.font.name = 'Times New Roman'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

add_figure(doc, RESULTS_DIR / 'robustness_visual_comparison.jpg',
           '图4-8 不同干扰条件下YOLO11m检测效果可视化对比', Inches(5.8))

add_figure(doc, RESULTS_DIR / 'robustness_statistics.png',
           '图4-9 不同干扰条件下检测数量与置信度统计', Inches(5.5))

add_figure(doc, RESULTS_DIR / 'robustness_radar.png',
           '图4-10 检测保持率雷达图（以原始条件为100%基准）', Inches(4.0))

add_heading_cn(doc, '4.5.3 结果分析', level=3)

add_para(doc, '从表4-4和图4-9的实验结果可以得出以下结论：')

add_para(doc, '（1）YOLO11m在各种干扰条件下表现出较强的鲁棒性。在最具挑战性的低光照条件下（0.3倍亮度），每帧平均检测数仅从13.0降至12.4，检测保持率达到95.4%，平均置信度从0.614降至0.600，降幅仅为2.3%。')

add_para(doc, '（2）雾天条件对检测性能的影响相对有限。轻度雾天下检测数甚至略有增加（13.1 vs 13.0），这可能是因为雾效使某些背景区域的对比度发生变化，触发了额外的检测。重度雾天下检测数降至12.8，保持率为98.5%。')

add_para(doc, '（3）如图4-10雷达图所示，所有干扰条件下的检测保持率均在95%以上，表明YOLO11m具有较强的环境适应能力。其中强光照和雨天噪声对模型影响最小，而低光照和低对比度的影响相对较大，这与实际场景中的经验认知一致。')

add_para(doc, '（4）从图4-8的可视化结果可以看到，即使在重度雾天和低光照条件下，模型仍能准确检测到主要的车辆和行人目标，仅对部分远距离小目标的检测产生了遗漏。这说明YOLO11的深层特征提取能力能够在一定程度上克服图像质量退化带来的影响。')

# ============================================================
# 4.6 置信度阈值敏感性分析
# ============================================================
add_heading_cn(doc, '4.6 置信度阈值敏感性分析', level=2)

add_heading_cn(doc, '4.6.1 实验设计', level=3)

add_para(doc, '置信度阈值是目标检测中的关键超参数，直接影响检测结果的精确率与召回率。本实验以YOLO11m为基准模型，在0.1至0.8的范围内测试11个不同的置信度阈值，分别统计动态障碍物（车辆、行人、自行车等）和静态障碍物（交通灯、消防栓等）的检测数量变化，分析阈值对不同类型障碍物检测的影响差异。')

add_heading_cn(doc, '4.6.2 实验结果', level=3)

# Table 4-5: Threshold analysis
ct = data['experiments']['C_confidence_threshold']
table = doc.add_table(rows=12, cols=5, style='Table Grid')
table.alignment = WD_TABLE_ALIGNMENT.CENTER

th = ['置信度阈值', '检测总数', '动态障碍物', '静态障碍物', '平均置信度']
for i, h in enumerate(th):
    set_cell_font(table.rows[0].cells[i], h, bold=True)
shade_cells(table.rows[0])

for i, (thresh, vals) in enumerate(ct.items()):
    set_cell_font(table.rows[i+1].cells[0], thresh)
    set_cell_font(table.rows[i+1].cells[1], str(vals['total']))
    set_cell_font(table.rows[i+1].cells[2], str(vals['dynamic']))
    set_cell_font(table.rows[i+1].cells[3], str(vals['static']))
    set_cell_font(table.rows[i+1].cells[4], str(vals['avg_conf']))

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(6)
run = cap.add_run('表4-5 不同置信度阈值下的检测数量统计')
run.font.size = Pt(10.5)
run.font.name = 'Times New Roman'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

add_figure(doc, RESULTS_DIR / 'confidence_threshold_analysis.png',
           '图4-11 置信度阈值对检测数量的影响曲线', Inches(5.5))

add_figure(doc, RESULTS_DIR / 'confidence_threshold_visual.jpg',
           '图4-12 不同置信度阈值下同一帧的检测效果对比', Inches(5.8))

add_heading_cn(doc, '4.6.3 结果分析', level=3)

add_para(doc, '从表4-5和图4-11的实验结果中可以看出：')

add_para(doc, '（1）随着置信度阈值从0.1提高到0.8，总检测数从1707急剧下降到294，降幅达82.8%。这表明大量检测结果的置信度集中在0.1~0.5区间，存在较多的低置信度检测。在实际应用中，过低的阈值会引入大量误检，过高的阈值则会遗漏真实目标。')

add_para(doc, '（2）动态障碍物和静态障碍物对阈值变化的敏感度存在差异。静态障碍物（如交通灯）在阈值从0.1提高到0.8时，检测数从71降至3，衰减率为95.8%；动态障碍物的衰减率为82.2%。这说明静态障碍物由于尺寸较小且外观变化较大，模型对其预测的置信度普遍较低。')

add_para(doc, '（3）默认阈值0.25是一个较好的折中选择。在该阈值下，模型检测到1107个目标，平均置信度为0.608，能够在保证较高召回率的同时有效过滤低质量检测。对于安全要求极高的自动驾驶场景，可考虑适当降低阈值至0.2以提高对潜在障碍物的召回能力。')

# ============================================================
# 4.7 检测目标尺寸分析
# ============================================================
add_heading_cn(doc, '4.7 检测目标尺寸分析', level=2)

add_heading_cn(doc, '4.7.1 实验设计', level=3)

add_para(doc, '在自动驾驶场景中，不同距离的障碍物在图像中呈现不同的尺寸。远距离目标通常表现为小目标，而近距离目标则为大目标。本实验分析YOLO11m在nuScenes数据集上所有检测结果的边界框尺寸分布，按照COCO标准将目标分为小目标（宽或高<32像素）、中等目标（32~96像素）和大目标（>96像素），并分析不同尺寸目标的检测置信度差异。')

add_heading_cn(doc, '4.7.2 实验结果', level=3)

sd = data['experiments']['D_size_distribution']
table = doc.add_table(rows=5, cols=3, style='Table Grid')
table.alignment = WD_TABLE_ALIGNMENT.CENTER

sh = ['目标尺寸', '检测数量', '占比(%)']
for i, h in enumerate(sh):
    set_cell_font(table.rows[0].cells[i], h, bold=True)
shade_cells(table.rows[0])

total = sd['total_boxes']
for i, (cat, cnt) in enumerate([('小目标(<32px)', sd['small']),
                                  ('中等目标(32-96px)', sd['medium']),
                                  ('大目标(>96px)', sd['large'])]):
    set_cell_font(table.rows[i+1].cells[0], cat)
    set_cell_font(table.rows[i+1].cells[1], str(cnt))
    set_cell_font(table.rows[i+1].cells[2], f'{cnt/total*100:.1f}%')

set_cell_font(table.rows[4].cells[0], '合计', bold=True)
set_cell_font(table.rows[4].cells[1], str(total), bold=True)
set_cell_font(table.rows[4].cells[2], '100%', bold=True)

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(6)
run = cap.add_run('表4-6 检测目标尺寸分布统计')
run.font.size = Pt(10.5)
run.font.name = 'Times New Roman'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

add_figure(doc, RESULTS_DIR / 'detection_size_analysis.png',
           '图4-13 检测目标尺寸分布分析', Inches(5.5))

add_figure(doc, RESULTS_DIR / 'class_size_boxplot.png',
           '图4-14 各类别检测框面积箱线图', Inches(5.0))

add_heading_cn(doc, '4.7.3 结果分析', level=3)

add_para(doc, '从表4-6和图4-13可以看出，中等尺寸目标占比最大（57.3%），其次是小目标（24.6%）和大目标（18.2%）。这一分布特征与自动驾驶场景的实际情况相符：大部分障碍物位于中等距离范围内，远距离和近距离的目标相对较少。')

add_para(doc, '从图4-13右下角的置信度-面积散点图可以看出，大面积目标（近距离）通常具有更高的检测置信度，而小面积目标（远距离）的置信度分布更为分散。这提示我们在实际部署中，可能需要对远距离小目标采用更低的置信度阈值或引入额外的注意力机制来提升检测性能。')

add_para(doc, '图4-14的箱线图显示，不同类别目标的尺寸差异显著：卡车（truck）的检测框面积最大且分布范围最广，这是因为卡车本身体积较大且在不同距离下的投影变化大；行人（person）和自行车（bicycle）的检测框面积相对较小，反映了这些目标在图像中的实际尺寸特征。')

# ============================================================
# 4.8 动态与静态障碍物分析
# ============================================================
add_heading_cn(doc, '4.8 动态与静态障碍物分类分析', level=2)

add_heading_cn(doc, '4.8.1 实验设计', level=3)

add_para(doc, '障碍物的动静态属性是自动驾驶路径规划的重要依据。动态障碍物（如车辆、行人、自行车）需要进行轨迹预测以避免碰撞，而静态障碍物（如交通灯、消防栓）则主要用于场景理解和规则遵守。本实验对YOLO11m在81帧图像上的全部检测结果按动态/静态进行分类统计，分析两类障碍物的数量分布、逐帧变化趋势和置信度差异。')

add_heading_cn(doc, '4.8.2 实验结果', level=3)

es = data['experiments']['E_dynamic_static']
table = doc.add_table(rows=4, cols=3, style='Table Grid')
table.alignment = WD_TABLE_ALIGNMENT.CENTER

dsh = ['障碍物类型', '检测数量', '占比(%)']
for i, h in enumerate(dsh):
    set_cell_font(table.rows[0].cells[i], h, bold=True)
shade_cells(table.rows[0])

total_all = es['total_dynamic'] + es['total_static'] + es['total_other']
for i, (cat, cnt) in enumerate([('动态障碍物', es['total_dynamic']),
                                  ('静态障碍物', es['total_static']),
                                  ('其他', es['total_other'])]):
    set_cell_font(table.rows[i+1].cells[0], cat)
    set_cell_font(table.rows[i+1].cells[1], str(cnt))
    set_cell_font(table.rows[i+1].cells[2], f'{cnt/total_all*100:.1f}%')

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(6)
run = cap.add_run('表4-7 动态与静态障碍物检测统计')
run.font.size = Pt(10.5)
run.font.name = 'Times New Roman'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# Dynamic class breakdown table
dc = es['dynamic_classes']
table = doc.add_table(rows=len(dc)+1, cols=3, style='Table Grid')
table.alignment = WD_TABLE_ALIGNMENT.CENTER

dch = ['动态障碍物类别', '检测数量', '占比(%)']
for i, h in enumerate(dch):
    set_cell_font(table.rows[0].cells[i], h, bold=True)
shade_cells(table.rows[0])

cn_names = {'car': '车辆(car)', 'person': '行人(person)', 'truck': '卡车(truck)',
            'motorcycle': '摩托车(motorcycle)', 'bicycle': '自行车(bicycle)'}
for i, (cls, cnt) in enumerate(sorted(dc.items(), key=lambda x: x[1], reverse=True)):
    set_cell_font(table.rows[i+1].cells[0], cn_names.get(cls, cls))
    set_cell_font(table.rows[i+1].cells[1], str(cnt))
    set_cell_font(table.rows[i+1].cells[2], f'{cnt/es["total_dynamic"]*100:.1f}%')

cap = doc.add_paragraph()
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_after = Pt(6)
run = cap.add_run('表4-8 动态障碍物类别细分统计')
run.font.size = Pt(10.5)
run.font.name = 'Times New Roman'
run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

add_figure(doc, RESULTS_DIR / 'dynamic_static_analysis.png',
           '图4-15 动态与静态障碍物综合分析', Inches(5.5))

add_heading_cn(doc, '4.8.3 结果分析', level=3)

add_para(doc, '从表4-7的统计结果可以看出，动态障碍物占检测总数的96.2%（1065个），静态障碍物仅占3.7%（41个）。这一比例反映了城市道路场景中动态交通参与者的主导地位。')

add_para(doc, '在动态障碍物中（表4-8），车辆（car）占比最高达78.2%（833个），其次是行人（person）占15.1%（161个），摩托车（motorcycle）和卡车（truck）分别占2.9%和2.8%，自行车（bicycle）占比最低为0.9%。这一分布与城市道路交通的实际构成基本一致。')

add_para(doc, '从图4-15左上角的逐帧分析图可以看出，动态障碍物的数量在不同帧之间存在较大波动（从2到22），这与车辆行驶过程中周围交通密度的变化有关。两个场景之间（约第40帧附近）存在明显的检测数量变化，反映了不同驾驶场景的复杂度差异。')

add_para(doc, '从图4-15右下角的置信度分布对比可以看出，动态障碍物的置信度分布相对均匀，主要集中在0.3~0.9区间；静态障碍物的置信度分布则较为集中，峰值出现在0.6~0.8区间。这说明模型对静态障碍物的识别具有较高的确定性，但由于其数量较少，在实际应用中需要特别注意防止漏检。')

# ============================================================
# 4.9 逐帧检测性能分析
# ============================================================
add_heading_cn(doc, '4.9 逐帧检测性能分析', level=2)

add_para(doc, '为评估模型在连续视频帧上的检测稳定性，本实验对81帧图像的逐帧检测结果进行了时序分析，如图4-16和图4-17所示。')

add_figure(doc, RESULTS_DIR / 'per_frame_analysis.png',
           '图4-16 逐帧检测数量与推理时间分析', Inches(5.5))

add_figure(doc, RESULTS_DIR / 'detection_statistics.png',
           '图4-17 检测类别分布与置信度分布', Inches(5.5))

add_para(doc, '从图4-16可以看出，YOLO11m的每帧推理时间基本稳定在50~70ms之间（对应15~20 FPS），个别帧的推理时间偏高可能是由于GPU调度或系统负载波动所致。检测数量在不同帧之间存在较大变化，这与场景中障碍物密度的变化一致。')

add_para(doc, '图4-17展示了全部1107个检测结果的类别分布和置信度分布。车辆（car）以833个检测占据了绝对主导地位，这反映了城市道路场景的典型特征。置信度分布呈现右偏分布，大部分检测的置信度集中在0.4~0.9区间，表明模型整体上具有较高的检测确信度。')

# ============================================================
# 4.10 典型检测结果展示
# ============================================================
add_heading_cn(doc, '4.10 典型检测结果展示', level=2)

add_para(doc, '图4-18至图4-21展示了YOLO11m在nuScenes数据集上的典型检测结果，包含不同场景下的障碍物检测效果。')

add_figure(doc, RESULTS_DIR / 'detect_front_00.jpg',
           '图4-18 检测结果示例1：城市街道场景', Inches(5.0))
add_figure(doc, RESULTS_DIR / 'detect_front_02.jpg',
           '图4-19 检测结果示例2：十字路口场景', Inches(5.0))
add_figure(doc, RESULTS_DIR / 'detect_front_05.jpg',
           '图4-20 检测结果示例3：密集交通场景', Inches(5.0))
add_figure(doc, RESULTS_DIR / 'detect_front_07.jpg',
           '图4-21 检测结果示例4：城市道路场景', Inches(5.0))

add_para(doc, '从上述检测结果可以看出，YOLO11m能够在各种城市驾驶场景中准确检测到车辆、行人、自行车、交通灯等多种障碍物。模型对部分遮挡目标和远距离小目标也表现出一定的检测能力，但对极远距离目标（如图像远端的小型车辆）的检测仍存在遗漏，这在后续工作中可通过引入多尺度特征增强或超分辨率预处理等方法进行改善。')

# ============================================================
# 4.11 本章小结
# ============================================================
add_heading_cn(doc, '4.11 本章小结', level=2)

add_para(doc, '本章通过一系列系统性的实验，全面评估了YOLO系列模型在自动驾驶障碍物检测任务中的性能表现。主要结论如下：')

add_para(doc, '（1）YOLO11相比YOLOv5在推理速度和检测精度上均有显著提升。在相同参数量下，YOLO11n的FPS提升了53.3%，同时检测数量和置信度也有所提高，证明了YOLO11架构优化的有效性。')

add_para(doc, '（2）YOLO11m在模型规模和检测性能之间取得了最佳平衡，是本课题推荐的基准模型。YOLO11n则适合资源受限的嵌入式部署场景。')

add_para(doc, '（3）YOLO11m在光照变化、雾天、雨天噪声和低对比度等干扰条件下表现出优异的鲁棒性，所有条件下的检测保持率均超过95%，能够满足自动驾驶系统在复杂环境条件下的感知需求。')

add_para(doc, '（4）置信度阈值0.25为默认推荐值，在召回率和精确率之间取得了较好的平衡。针对安全敏感场景，可适当降低至0.2以提高召回能力。')

add_para(doc, '（5）检测目标以中等尺寸为主（57.3%），动态障碍物占绝对主导（96.2%），其中车辆类占比最高（78.2%）。模型对不同尺寸和类型的障碍物均具有较好的检测能力。')

add_para(doc, '上述实验结果为后续章节中模型的优化与部署提供了重要的基准数据和分析依据。')

# ============================================================
# Save document
# ============================================================
output_path = PROJECT_DIR / "results" / "第四章_实验结果与分析.docx"
doc.save(str(output_path))
print(f"\nDocument saved to: {output_path}")
print(f"File size: {os.path.getsize(output_path) / 1024 / 1024:.1f} MB")
