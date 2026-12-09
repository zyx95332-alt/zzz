# 单目标检测课程设计

本仓库保存课程报告配套实验代码与指标。图像样例由程序运行后生成。

GitHub 仓库（公开）：https://github.com/zyx95332-alt/zzz

## 文件

- `detector_experiment.py`：合成图像生成、MLP 训练和指标评估。
- `results/metrics.json`：实际运行记录的实验参数和结果。
- `build_report.py`：由实验指标生成 PDF 的脚本。

## 运行

需要 Python 3、NumPy 和 Pillow：

```powershell
python -m pip install numpy pillow
python detector_experiment.py --output results
```

使用默认参数会复现报告中的设置：训练集 900 张、测试集 240 张、18 轮、随机种子 20261122/20261123。数据全由程序本地合成，不需要网络、GPU 或预训练权重。指标可能因 NumPy/BLAS 实现产生末位浮动。

需要重新生成 PDF 时，还需安装 ReportLab 并使用可显示中文的字体；按课程格式指定姓名、学号和文件名：

```powershell
python -m pip install reportlab
python build_report.py --student-name "姓名" --student-id "学号" --output "学号-姓名.pdf"
```

报告 PDF 单独提交；公开仓库不包含个人报告文件。

