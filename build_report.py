from pathlib import Path
import argparse
import json
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak,
    Table, TableStyle, Image, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, String, Line, Rect
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.charts.barcharts import VerticalBarChart

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--student-name", default="")
parser.add_argument("--student-id", default="")
parser.add_argument("--repo-url", default="https://github.com/zyx95332-alt/zzz")
parser.add_argument("--output", default="目标检测课程设计报告.pdf")
args = parser.parse_args()
REPO_URL = args.repo_url
OUT = ROOT / args.output
METRICS = json.loads((ROOT / "results" / "metrics.json").read_text(encoding="utf-8"))
FONT = Path("C:/Windows/Fonts/msyh.ttc")
BOLD = Path("C:/Windows/Fonts/msyhbd.ttf")
pdfmetrics.registerFont(TTFont("CJK", str(FONT), subfontIndex=0))
pdfmetrics.registerFont(TTFont("CJKB", str(BOLD)))
pdfmetrics.registerFontFamily("CJK", normal="CJK", bold="CJKB", italic="CJK", boldItalic="CJKB")

NAVY = colors.HexColor("#12233F")
BLUE = colors.HexColor("#1D5D91")
TEAL = colors.HexColor("#078A87")
PALE = colors.HexColor("#EAF2F7")
INK = colors.HexColor("#233247")
MUTED = colors.HexColor("#617184")
ORANGE = colors.HexColor("#E08A37")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleCN", fontName="CJKB", fontSize=25, leading=36, textColor=NAVY, alignment=TA_CENTER, spaceAfter=9))
styles.add(ParagraphStyle(name="SubCN", fontName="CJK", fontSize=12, leading=20, textColor=BLUE, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="H1CN", fontName="CJKB", fontSize=16, leading=23, textColor=NAVY, spaceBefore=2, spaceAfter=9))
styles.add(ParagraphStyle(name="H2CN", fontName="CJKB", fontSize=11.3, leading=17, textColor=BLUE, spaceBefore=7, spaceAfter=4))
styles.add(ParagraphStyle(name="BodyCN", fontName="CJK", fontSize=9.3, leading=15.4, textColor=INK, alignment=TA_LEFT, spaceAfter=5))
styles.add(ParagraphStyle(name="SmallCN", fontName="CJK", fontSize=8, leading=12.3, textColor=INK, spaceAfter=3))
styles.add(ParagraphStyle(name="CaptionCN", fontName="CJK", fontSize=8, leading=11, textColor=MUTED, alignment=TA_CENTER, spaceBefore=3, spaceAfter=5))
styles.add(ParagraphStyle(name="CoverMeta", fontName="CJK", fontSize=10, leading=23, textColor=INK, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="Callout", fontName="CJKB", fontSize=10, leading=16, textColor=BLUE, alignment=TA_CENTER))

def P(text, style="BodyCN"):
    return Paragraph(text, styles[style])

def header_footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#D9E2EB")); canvas.setLineWidth(.5)
        canvas.line(20*mm, h-15*mm, w-20*mm, h-15*mm)
        canvas.setFont("CJK", 8); canvas.setFillColor(MUTED)
        canvas.drawString(20*mm, h-11.5*mm, "深度学习课程设计 | 目标检测小型实验")
    canvas.setStrokeColor(colors.HexColor("#D9E2EB")); canvas.setLineWidth(.5)
    canvas.line(20*mm, 14*mm, w-20*mm, 14*mm)
    canvas.setFont("CJK", 8); canvas.setFillColor(MUTED)
    canvas.drawString(20*mm, 9*mm, "受控合成数据实验 · 结果可由配套代码复现")
    canvas.drawRightString(w-20*mm, 9*mm, f"{doc.page}")
    canvas.restoreState()

def table(data, widths, header=True, font=8.5):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds = [
        ("FONTNAME", (0,0), (-1,-1), "CJK"), ("FONTSIZE", (0,0), (-1,-1), font),
        ("TEXTCOLOR", (0,0), (-1,-1), INK), ("LEADING", (0,0), (-1,-1), 12),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"), ("GRID", (0,0), (-1,-1), .35, colors.HexColor("#D7E0E8")),
        ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]
    if header:
        cmds += [("BACKGROUND", (0,0), (-1,0), NAVY), ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("FONTNAME", (0,0), (-1,0), "CJKB")]
        if len(data)>1: cmds += [("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, PALE])]
    t.setStyle(TableStyle(cmds)); return t

def make_architecture():
    d=Drawing(470, 77)
    boxes=[(2, "24×24 RGB\n像素输入"),(103,"展平\n1 728维"),(204,"隐藏层1\n64 ReLU"),(305,"隐藏层2\n64 ReLU"),(406,"边界框\ncx, cy, w, h")]
    for i,(x,label) in enumerate(boxes):
        fill = [PALE,PALE,colors.HexColor("#D9EBF5"),colors.HexColor("#D9EBF5"),colors.HexColor("#D8F0EC")][i]
        d.add(Rect(x,18,62,42,fillColor=fill,strokeColor=colors.HexColor("#AFC2D1"),strokeWidth=1))
        lines=label.split("\n")
        d.add(String(x+31,42,lines[0],fontName="CJKB",fontSize=8,fillColor=NAVY,textAnchor="middle"))
        d.add(String(x+31,29,lines[1],fontName="CJK",fontSize=7,fillColor=INK,textAnchor="middle"))
        if i < len(boxes)-1:
            d.add(Line(x+63,39,x+97,39,strokeColor=TEAL,strokeWidth=1.5))
            d.add(Line(x+92,42,x+97,39,strokeColor=TEAL,strokeWidth=1.5)); d.add(Line(x+92,36,x+97,39,strokeColor=TEAL,strokeWidth=1.5))
    return d

def chart():
    vals=METRICS["models"]["MLP-64"]["loss_curve"]
    d=Drawing(460,145)
    lp=LinePlot(); lp.x=48; lp.y=27; lp.height=103; lp.width=385
    lp.data=[[(i+1,v) for i,v in enumerate(vals)]]
    lp.lines[0].strokeColor=TEAL; lp.lines[0].strokeWidth=2
    lp.xValueAxis.valueMin=1; lp.xValueAxis.valueMax=len(vals); lp.xValueAxis.valueStep=2
    lp.yValueAxis.valueMin=0; lp.yValueAxis.valueMax=max(vals)*1.08; lp.yValueAxis.valueStep=.002
    lp.xValueAxis.labelTextFormat="%d"; lp.yValueAxis.labelTextFormat="%.3f"
    lp.xValueAxis.labels.fontName="Helvetica"; lp.xValueAxis.labels.fontSize=7
    lp.yValueAxis.labels.fontName="Helvetica"; lp.yValueAxis.labels.fontSize=7
    lp.xValueAxis.strokeColor=colors.HexColor("#9EADBA"); lp.yValueAxis.strokeColor=colors.HexColor("#9EADBA")
    d.add(lp)
    d.add(String(240,3,"训练轮次（epoch）",fontName="CJK",fontSize=8,fillColor=MUTED,textAnchor="middle"))
    d.add(String(8,103,"MSE",fontName="CJK",fontSize=8,fillColor=MUTED))
    return d

story=[]
# Page 1: Cover and abstract
story += [Spacer(1,24*mm), P("深度学习课程设计报告", "SubCN"), Spacer(1,8*mm),
          P("面向受控场景的单目标\n神经网络边界框回归实验", "TitleCN"),
          P("Controlled Single-Object Detection with a Lightweight Neural Regressor", "SubCN"),
          Spacer(1,13*mm)]
meta = [[P("课程", "CoverMeta"), P("深度学习课程设计（2026 秋季）", "CoverMeta")],
        [P("研究方向", "CoverMeta"), P("目标检测 / 单目标定位", "CoverMeta")],
        [P("作者", "CoverMeta"), P(args.student_name or "________________", "CoverMeta")],
        [P("学号", "CoverMeta"), P(args.student_id or "________________", "CoverMeta")],
        [P("GitHub 代码", "CoverMeta"), P(f'<link href="{REPO_URL}" color="#1D5D91">{REPO_URL}</link>', "CoverMeta")]]
t=Table(meta,colWidths=[36*mm,105*mm],hAlign="CENTER")
t.setStyle(TableStyle([("FONTNAME",(0,0),(-1,-1),"CJK"),("BACKGROUND",(0,0),(0,-1),PALE),("BOX",(0,0),(-1,-1),.6,colors.HexColor("#D7E0E8")),("INNERGRID",(0,0),(-1,-1),.35,colors.HexColor("#D7E0E8")),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6)]))
story += [t, Spacer(1,16*mm), P("摘　要", "H1CN"),
          P("目标检测需要同时回答“图中有什么”和“它在哪里”。本实验聚焦一个边界清晰的入门问题：轻量神经网络能否从低分辨率图像中定位单个矩形目标？使用程序生成的带噪背景图像，训练两种规模的多层感知机（MLP），直接回归目标框中心与宽高，并以固定中心框作为基线。随机种子固定，训练集 900 张、测试集 240 张，评价平均交并比（IoU）、IoU≥0.5 召回率和中心误差。64 隐藏单元模型测试平均 IoU 为 0.759，IoU≥0.5 召回率为 95.8%，优于固定框基线的 0.145 平均 IoU。结果验证了该模型对合成受控任务的学习能力，同时也暴露出实验与真实场景之间的显著差距。", "BodyCN"),
          P("关键词：目标检测；边界框回归；多层感知机；合成数据；IoU", "SmallCN"),
          Spacer(1,10*mm), P("实验性质说明", "H2CN"),
          P("本文报告的是实际运行得到的合成数据实验结果。数据由配套代码现场生成，不是 COCO 等真实图像基准；实验不声称复现 YOLO，也不将结果外推为自然场景检测性能。", "BodyCN"), PageBreak()]
# Page 2
story += [P("1　研究问题与技术背景", "H1CN"),
          P("1.1　问题定义", "H2CN"),
          P("给定一张 24×24 RGB 图像，图中恰有一个亮矩形，背景包含轻微随机噪声。模型输出一个归一化边界框 (cx, cy, w, h)，其中 (cx, cy) 为框中心，w、h 为宽和高。问题是：在训练样本有限且测试图由独立随机种子生成时，模型能否学到位置与尺度的映射？改变隐藏层宽度是否会带来可测的定位收益？"),
          P("该问题把目标检测的核心——从图像估计目标位置——缩小到可控任务，便于检查数据、标注、训练和评估的完整链路。它不能覆盖多类别、多目标、遮挡或复杂背景，但适合作为检测器回归头的教学性验证。"),
          P("1.2　技术背景与选择", "H2CN"),
          P("经典单阶段检测器将类别判断与边界框预测整合在一次前向计算中。YOLO 将检测视作统一的回归问题，直接预测边界框与类别概率[1]。本实验借鉴“图像到框的端到端预测”这一基本思路，刻意采用更小的 MLP 和单框输出，以便将注意力放在标注定义、坐标回归、基线比较和指标解释上。该实现不是 YOLO 架构的复刻：它没有卷积特征提取、网格预测、多框匹配、类别分支或非极大值抑制。"),
          P("公开检测基准 COCO 使用复杂日常场景和多目标标注，反映自然图像中类别、尺度及遮挡的多样性[2]。本课程实验不用 COCO，而自行生成小型数据，以避免外部下载并确保样本和标签完全可追溯。简化带来可复现性，也限制了结论的外部有效性。"),
          P("2　数据与实验环境", "H1CN"),
          table([["项目","设置"],["来源","本地程序生成；无外部图像或预训练权重"],["样本划分","训练 900 张；独立测试 240 张"],["图像与目标","24×24 RGB；单个亮矩形；深色高斯噪声背景"],["目标变化","矩形宽高各 5–11 像素；位置在合法范围内随机"],["数据随机种子","训练 20261122；测试 20261123"],["实现依赖","Python、NumPy、Pillow；无需 GPU、PyTorch 或网络"],["训练配置","Adam；批次 32；18 轮；坐标均方误差"],["模型对比","隐藏层宽度 16 与 64；每个模型两层 ReLU"]], [36*mm,124*mm]), PageBreak()]

# Page 3
story += [P("3　方法、设计与实现", "H1CN"),
          P("3.1　数据生成与标注", "H2CN"),
          P("每张图像由随机噪声背景和一个亮矩形组成。生成器先采样整数宽高及左上角坐标，再将矩形像素写入 RGB 图像，并同步计算归一化中心点与宽高作为真值标签。图像生成与标注共用同一组几何参数，避免人工标注误差。训练和测试使用不同的随机种子，测试样本不会参与梯度更新。"),
          P("3.2　模型与损失", "H2CN"), make_architecture(),
          P("图 1　实验模型的数据流。MLP-64 的两个隐藏层各含 64 个 ReLU 单元；MLP-16 对照组各含 16 个。输出经 Sigmoid 限制在 [0,1]。", "CaptionCN"),
          P("输入像素展平为 1 728 维向量。网络采用两层全连接隐藏层和四维输出层，分别预测 cx、cy、w、h。训练目标是四个归一化坐标的均方误差（MSE）；优化器为 Adam，学习率 0.001，批次 32，训练 18 轮。参数以固定种子初始化，按每轮随机顺序抽取小批次。该轻量模型参数规模约为 0.12M（宽度 64），未使用预训练权重。"),
          P("3.3　对照与评估", "H2CN"),
          P("设置两个模型容量（MLP-16、MLP-64）比较宽度影响，并增加固定中心、8×8 像素预测框作为非学习基线。对每张测试图计算预测框与真值框的 IoU；报告平均 IoU、IoU≥0.5 的样本比例（单目标设置下可视作该阈值下的召回率）和中心点欧氏误差（像素）。IoU 是预测框与真值框交集面积除以并集面积；COCO 官方评估会跨多个 IoU 阈值计算 AP，本实验只报告单一目标、固定阈值的简化指标[3]。"),
          P("运行方式：python detector_experiment.py --output results。脚本会生成 metrics.json、预测数组和若干测试样例可视化；默认参数即本文所用设置。", "SmallCN"), PageBreak()]

# Page 4
m16=METRICS["models"]["MLP-16"]; m64=METRICS["models"]["MLP-64"]; base=METRICS["baseline_constant_box"]
story += [P("4　实验结果", "H1CN"),
          P("4.1　定量比较", "H2CN"),
          table([["方法","平均 IoU ↑","IoU≥0.5 召回率 ↑","中心误差（像素） ↓"],
                 ["固定中心框",f"{base['mean_iou']:.3f}",f"{base['recall_iou_0_5']*100:.1f}%",f"{base['mean_center_error_px']:.2f}"],
                 ["MLP-16",f"{m16['mean_iou']:.3f}",f"{m16['recall_iou_0_5']*100:.1f}%",f"{m16['mean_center_error_px']:.2f}"],
                 ["MLP-64",f"{m64['mean_iou']:.3f}",f"{m64['recall_iou_0_5']*100:.1f}%",f"{m64['mean_center_error_px']:.2f}"]], [37*mm,34*mm,43*mm,46*mm]),
          Spacer(1,5), P("表 1　240 张独立测试图上的结果。箭头表示指标期望方向。", "CaptionCN"),
          P("MLP-64 的平均 IoU 为 0.759，阈值召回率为 95.8%，平均中心误差为 0.75 像素。相较固定框基线，平均 IoU 增加 0.614，中心误差下降 5.78 像素。MLP-16 达到 0.607 平均 IoU，显示较小网络也能学习位置，但其定位质量低于 MLP-64。训练坐标 MSE 从 0.0117 降至 0.000259，说明优化过程总体收敛；测试指标仍是判断泛化的依据。"),
          P("4.2　训练过程与案例", "H2CN"), chart(),
          P("图 2　MLP-64 每轮训练坐标 MSE。下降趋势表明模型逐渐拟合训练生成规则；后期小幅波动来自批次随机顺序。", "CaptionCN")]
examples=ROOT/"results"/"examples"
imgs=[]
for i in range(1,5):
    p=examples/f"example_{i}.png"
    if p.exists(): imgs.append(Image(str(p), width=37*mm, height=37*mm))
if imgs:
    t=Table([imgs],colWidths=[39*mm]*len(imgs),hAlign="CENTER")
    t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"),("BOX",(0,0),(-1,-1),.3,colors.HexColor("#D7E0E8")),("LEFTPADDING",(0,0),(-1,-1),1),("RIGHTPADDING",(0,0),(-1,-1),1)]))
    story += [t, P("图 3　测试样例可视化：绿色为真值框，红色为预测框。示例文件由脚本自动生成。", "CaptionCN")]
story += [PageBreak()]

# Page 5
story += [P("5　分析、局限与结论", "H1CN"),
          P("5.1　结果分析", "H2CN"),
          P("在本实验的分布内，MLP 学会了从亮度区域推断矩形位置及尺度。模型相较常数基线的提升说明其利用了输入像素信息；加宽隐藏层也改善了平均 IoU 与中心误差，符合任务规律可由更高容量模型更充分拟合的观察。另一方面，IoU 均值 0.759 低于阈值召回率给人的直观印象，提示部分框仍有明显尺度或位置偏差。单一阈值召回率无法完整反映定位质量，后续应补充多阈值 AP、误差分布和置信区间。"),
          P("5.2　局限与改进", "H2CN"),
          P("第一，数据仅含单个规则矩形和简单噪声，未包含真实物体纹理、复杂背景、遮挡、光照变化或多目标匹配；高测试分数不代表现实图像性能。第二，模型使用展平像素的全连接网络，缺少卷积的空间归纳偏置；图像轻微平移时，模型需要重新从样本中学习对应模式。第三，坐标 MSE 对框重叠没有直接优化，可能造成坐标误差与 IoU 评价不一致。第四，结果是单次固定随机种子实验，没有跨种子方差或统计显著性分析。"),
          P("可行的后续步骤包括：改用带卷积层的轻量检测头；扩展到多种形状和多个目标，并实现置信度、类别与框回归分支；增加尺度、噪声和遮挡增强；在真实公开数据集上按官方协议评估 AP@[.50:.95]；使用多个随机种子报告均值与标准差。若转向农业场景，可采集并标注作物病斑或田间杂草图像，再对照通用检测器进行迁移学习，但需单独讨论拍摄条件和类别不平衡。"),
          P("5.3　结论", "H2CN"),
          P("本课程实践构建并运行了从合成数据生成、边界框监督、神经网络训练到 IoU 评价的完整小型检测流程。MLP-64 在本次独立合成测试集上取得 0.759 平均 IoU和 95.8% 的 IoU≥0.5 召回率，超过较小 MLP 与固定框基线。实验支持“轻量网络能够学习受控单目标定位”这一有限结论；它不构成对自然场景检测器的性能证明。代码固定随机种子并写出指标与可视化，便于复核和继续扩展。"),
          P("参考文献", "H2CN"),
          P("[1] Redmon J, Divvala S, Girshick R, Farhadi A. You Only Look Once: Unified, Real-Time Object Detection. Proceedings of CVPR, 2016. https://arxiv.org/abs/1506.02640", "SmallCN"),
          P("[2] Lin T-Y, Maire M, Belongie S, et al. Microsoft COCO: Common Objects in Context. ECCV, 2014. https://arxiv.org/abs/1405.0312", "SmallCN"),
          P("[3] COCO Consortium. Detection Evaluation. https://cocodataset.org/#detection-eval", "SmallCN"),
          Spacer(1,4), P("复现材料：detector_experiment.py、results/metrics.json、results/examples/。GitHub 仓库链接见报告首页。", "SmallCN")]

doc=SimpleDocTemplate(str(OUT),pagesize=A4,rightMargin=20*mm,leftMargin=20*mm,topMargin=21*mm,bottomMargin=20*mm,title="面向受控场景的单目标神经网络边界框回归实验",author="深度学习课程设计")
doc.build(story,onFirstPage=header_footer,onLaterPages=header_footer)
print(OUT)

