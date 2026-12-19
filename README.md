# Amazon JP Catalog Agent

面向 Amazon 日本站的商品资料准备与复核工具。用 Codex Skill 组织资料核实、日语拟稿和后台回读，用 Python 检查规格表与图片文件，输出可离线打开的 HTML 审核页。

**项目边界**　已实际验证通用采集箱的日语文案保存与重开核对。日本站认领、正式发布和图片长期托管仍待验证。仓库不包含登录会话或发布接口。

## 从一个案例开始

原项目处理过 4 色 × 6 码、共 24 个组合。编辑页只显示部分变体，公共图库与变体图分开管理。为避免漏项，工作流以确认后的组合表逐行对照后台，并将保存成功和重开核对分开记录。

[演示数据](examples/demo) 保留这一规模，使用虚构编号和占位文件名。实际任务按可售组合建表，不推断所有排列都存在。

## 运行示例

需要 Python 3.10+。在仓库根目录执行以下命令，无需登录或联网访问业务后台。

```bash
python -m pip install -r requirements.txt
python skills/dxm-jp-catalog/scripts/review.py examples/demo --expected 24 --data-only
```

打开 `examples/demo/本地复核.html`。预期为 24 行规格、3 项核对、0 项文件问题。演示模式跳过实图校验，页面仍会保留待人工确认的事项。脚本保护已有报告，再次运行前请将报告改名归档。

## 处理自己的资料

1. 将 [模板](skills/dxm-jp-catalog/assets) 复制到本地 `work/item`，把可用图片放入其 `images` 子目录。按 UTF-8 保存 CSV。
2. 在规格表中逐行填写已确认的组合、拟用 SKU 与图片文件名。把来源、冲突和待补证项写入核对表。
3. 运行下方命令。默认检查图片能否读取、主图是否存在及宽高是否均超过 1600 像素。该尺寸是项目内部标准。
4. 人工复查图片与款式、日语描述及事实依据。退出码 0 仅代表文件检查通过。

```bash
python skills/dxm-jp-catalog/scripts/review.py work/item
python -m unittest discover -s tests -v
```

## 交给 AI 继续处理

将 [dxm-jp-catalog](skills/dxm-jp-catalog) 整个目录放入 Codex 的技能目录，或让助手先阅读 [SKILL.md](skills/dxm-jp-catalog/SKILL.md)。后台操作另需可用的浏览器工具、店铺权限和明确的写入范围。

> 请用 $dxm-jp-catalog 复核 work/item 的资料，对照证据整理日语拟稿，分列已确认、资料冲突和待补证项。仅生成本地审核包，暂不写入后台。

[工作流与验证记录](docs/workflow.md) · [商品核对](skills/dxm-jp-catalog/references/核对.md) · [后台操作](skills/dxm-jp-catalog/references/后台.md) · [图文规范](skills/dxm-jp-catalog/references/图文.md) · [交付说明](skills/dxm-jp-catalog/references/交付.md)
