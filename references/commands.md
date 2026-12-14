# 脚本和检查命令

示例中的目录请换成自己的路径。多行写法适用于 Bash，在 PowerShell 中请去掉行尾反斜杠并把每条命令写在一行。示例中的 50 MB 只适用于有此限制的项目。


建议 Python 3.11 或更高版本。原稿预检和初始化只需标准库。图像和案例库工具需要 Pillow，Word 同步需 lxml，依赖见 requirements-library.txt 和 requirements-sync.txt。

```bash
# 复制原稿并建立隔离工作区。目标目录必须不存在。
python scripts/init_revision.py \
  --source "/path/to/source_editable.pptx" \
  --order-reference "/path/to/order_reference.pptx" \
  --project-dir "/path/to/new_revision_workspace"

# 结构检查，不改PPT。
python scripts/pptx_preflight.py "/path/to/final_editable.pptx" \
  --report "/path/to/qc/editable.json"

# 图片版检查；50MB为50,000,000字节。
python scripts/pptx_preflight.py "/path/to/final_images.pptx" \
  --report "/path/to/qc/images.json" --max-mb 50 \
  --compare "/path/to/final_editable.pptx"

# 自测只使用临时构造的结构样本，不修改用户PPT。
python -m unittest discover -s tests -v
```

`pptx_preflight.py`核对压缩包结构、可见页顺序、文本/图片对象、声明字体、基础越界候选、内部文件引用、字节数及两版页数/页面尺寸。它**不渲染、不判定事实正确、不检查字体安装，也不能自动认定所有重叠、图像清晰度和可编辑性合格**。详细能力及边界见`references/quality-gates.md`。


