![Objectarium — NL-004](assets/evolution-R0-to-S1_5.jpg)

# Objectarium — 小物博物馆

**NightLab 004 · `NL-004-objectarium`**

**From a single image to a digital collectible — and eventually, a physical object.**
**从一张图，到一件数字藏品——再到现在的一件实体小物。**

English: [README.md](README.md)

> 一张照片（或一张 AI 生成的设计图）→ 官方预处理裁成 518 px → 本机 Mac 上跑 **FLiTo 1-step** →
> 3D 高斯 splat + 带顶点色的 SDF 网格。12 件原创"小物"被收录、审计、修复；其中一件——鲸鱼与灯塔——
> 一路推进到 **90 mm 全彩尼龙询价候选，估算到手 ≈ 82 元**。
> **本轮还没有实际打印过任何一件。** 这是实验，不是产品。

状态：**v0.1.0（Phase 1–6.5，2026-12-27/28）**，已冻结。全程本机、无云服务、无付费 API、未联系打印商。

### 三个实验问题

| # | 问题 | 简短回答（证据见 docs） |
|---|---|---|
| 1 | 单张照片能在本地 Mac 上变成可收藏的 3D 物件吗？ | **能，作为数字藏品**——每件 5–9 s；可水密的 3DGS + SDF 网格；典型缺陷是薄壳与脱离的细小部件 → `docs/reconstruction-quality.md` |
| 2 | AI 生成的设计图比真实产品照片能产出更有说服力的 3D 物件吗？ | **AI 设计图是干净得多的输入**（单物件、布光均匀、无文字/高光）→ 同一管线失败更少；GPT 与 Neon 两个生成器在同 3 组题 × 2 类设计上对照 → `docs/cross-model-experiment.md` |
| 3 | 这些数字物件能变成买得起的、可制造的桌面雕塑吗？ | **未验证，但看起来可行**——90 mm 全彩尼龙估算 ≈ 82 元（含运费 8 元），落在 100 元预算内；但壁厚（约 39% 表面积 <1.2 mm）与供应商是否接受未知 → `docs/printability.md` |

---

## 藏品精选

**鲸鱼与灯塔**（Neon 设计）的结构修复谱系 R0 → R1 → S1.5（90 mm）。实时 3D（GLB，顶点色，无光照）：

![Whale & Lighthouse — S1.5 90 mm turntable](assets/turntable_S15_90.gif)

| GPT 设计 — 6 件，各 6 视角 | Neon 设计 — 6 件，各 6 视角 |
|---|---|
| ![GPT overview](assets/overview_gpt_6.jpg) | ![Neon overview](assets/overview_neon_6.jpg) |

*左：518 px 输入 + 6 个 SPZ 视角（雨衣狐狸与纸船 / 山间小屋 / 鲸鱼灯塔；A、B 两类设计）。右：另一图像生成器对同六个题面的结果。*

同一题面、两个图像生成器（GPT-A / GPT-B / Neon-A / Neon-B）——狐狸：

![Fox 2x2](assets/compare_D01_fox_2x2.jpg)

同一题面——鲸鱼与灯塔：

![Whale 2x2](assets/compare_D03_whale_2x2.jpg)

---

## 流程 — 图片 → SPZ / GLB

```
设计图（PNG/JPEG，1024–1254 px）
   │ 官方 FLiTo /preprocess（crop + bria-rmbg + 保持光轴 → 518×518 RGBA）
   ▼
518 px RGBA ──► FLiTo 1-step（flito_1step.ckpt，seed 20261227，meanflow · euler · cfg 1.0 · MPS/MLX）
   │
   ├── 采样 3.0–5.4 s · 解码 1.4–3.9 s → 3D 高斯（0.59–0.98 M）──► .ply ──► .spz（1.9–3.6 s）
   │
   └── FlexiCubes SDF 网格（15–34 s）──► GLB（0.6–1.04 M 三角面，float COLOR_0 顶点色）
                                                   │
                    审计 / 清理 / 重建 ◄──────────┘
        trimesh + Open3D + manifold3d（布尔并）+ xatlas（UV/贴图）+ PrusaSlicer CLI（切片）
```

- **本机环境**：Apple M3 Max，128 GB；官方 FLiTo 工具链 + `pixi`；MPS + MLX 解码器；Python 审计栈
  （trimesh 4.12、Open3D 0.19、scipy、pygltflib、PIL、xatlas、manifold3d）。
- **权重、FLiTo 源码、Python/Node 环境都不在本仓库**——见 `docs/local-inference.md` 与 `THIRD_PARTY_NOTICES.md`。

## 交互式博物馆

`museum/` 是自包含静态页（只依赖 three.js，无构建）：

```bash
cd museum && python3 -m http.server 8080     # → http://127.0.0.1:8080/
```

拖拽旋转、滚轮缩放、正/背/左/右/顶/底视角、自动旋转，并可同时对照"原始设计图"与"实际三维重建结果"。
随仓库附 4 件原创：NL5-10-S15（Neon 鲸鱼，S1.5 90 mm 修复候选）、NL5-06-R1（GPT 鲸鱼，清理后 R1）、
NL5-01（GPT 狐狸）、NL5-09（Neon 狐狸）。每件都显示其自身 `COLOR_0` 顶点色（无光照）。

## 12 件原创实验结果

3 个题材 × 2 类设计 × 2 个图像生成器；同一预处理、同一模型、同一种子、单槽串行。

| | GPT（1254² PNG） | Neon（1024² JPEG） |
|---|---|---|
| 每件高斯数 | 682k – 982k（中位 ≈790k） | 589k – 820k（中位 ≈705k） |
| 连通分量（中位） | 157 | 121 |
| 主壳水密 | 1 / 6 | 2 / 6 |
| 边界边（合计） | 1506 | 730 |
| 面朝向一致 | 0 / 6 | 0 / 6 |

**典型失败模式**：中空双层薄壳（壁厚中位 1.44 mm，23% <0.8 mm）；细绳/水滴/海鸥细线/浪花尖脱离成
小壳——某鲸鱼网格里**三只海鸥壳钻进了鲸体空腔**；每件 90–171 片 0.07–0.1 mm 的悬浮平贴片；所有
GLB 面朝向都不一致；背面与底面是"合理的猜测"；顶点色没有色彩管理。

## NL5-10 — R0 到 S1.5

![R0 → S1.5](assets/structural_before_after.jpg)

| 版本 | 改动 | 体积 @100 mm | 关键数字 |
|---|---|---|---|
| R0 | 原始 SDF GLB | — | 105 分量，主件 98.88%，水密，面朝向 ✗ |
| R1 | 修面朝向；清 92 个无意义壳（平贴片+亚毫米点）；保留设计小件 | 20.68 cm³ | 水密、边界/非流形 0、13 分量 |
| R2 | + 底座垫 + 腰柱套（仍为独立重叠壳） | 28.9 cm³ | 弱截面移到 z 32 |
| S1 | + 全柱加粗套筒（端部圆角） | 30.7 cm³ | 弱截面 → z 26；应力需求下降 |
| S2 | + 第二根浪柱支撑（备选） | 27.8 cm³ | 双支撑，未布尔并 |
| **S1.5** | **平滑全高套筒**（二次中心轴、向背面偏厚、端部圆角）+ **倒角底座垫**，**布尔并（manifold）** | **20.82 cm³ @90 mm** | 3 分量（融合实体 + 2 浪花碎片）、0 空腔、水密；2N 尾载 σ 1.15 MPa；倾覆角 24.8° |

![Structural diagnostic](assets/structural_diagnostic.png)

![Wall thickness bands, S1.5](assets/thickness_S15_90.png)

S1.5（90 mm）射线法壁厚（2 万采样）：中位 **1.42 mm**；表面积低于 **0.6 / 0.8 / 1.0 / 1.2 mm = 16.1 / 23.1 / 30.2 / 38.5 %**。
承载区 <1.2 mm：40.1%，装饰区 30.2%。结构筛查是手算简化梁——**非 FEA、非认证**。细节见 `docs/structural-repair.md`。

![Slicing preview](assets/slice_preview.png)

无头 PrusaSlicer 2.9.8（MK4S 0.4 喷嘴 / 0.20 mm SPEED / PLA / snug 支撑）：R2 100 mm → 模型 26.96 g +
支撑 33.08 g = 60.04 g，5h58m。支撑占耗材 52–56%（鲸腹、尾鳍、胸鳍、灯塔檐、浪花尖都是悬空）。
**切片只是求解器实验，不等于强度或全彩可行性验证。**

## NL5-06 — 二维改图 vs 三维后处理

![Design edit](assets/nl506_design_edit.jpg)

- **二维改图**：在输入图里删掉两只海鸥和细线，重跑 3 个种子 → **0/3 水密**（边界边 450–588，闭合体积≈0）。
- **三维后处理**（在原图结果上删海鸥/细线/浮滴 + 平底贴片，主壳不动）：分量 198→10 / 144→13 / 187→9，
  去掉面积 3.0–5.4%，**3/3 水密、边界 0**。鲸背喷水与部分细线属于主壳，不切主壳就去不掉。

## 实测性能、成本与局限

| | 实测 |
|---|---|
| 官方预处理 | 每张 11.4 – 23.3 s（首次要加载 rembg onnx） |
| 1-step 生成 | 每件 4.9 – 8.8 s（含解码/保存） |
| SPZ 压缩 | 1.9 – 3.6 s |
| SDF 网格（GLB） | 15 – 34 s |
| 12 件端到端 | ≈ 12–15 分钟（含 3 次模型加载与 144 张审阅渲染） |
| 切片（PrusaSlicer CLI） | 每个模型 ≈ 6 s |
| 90 mm 全彩尼龙估算（S1.5） | 20.82 cm³ → 21.03 g → 73.6 + 8 = **81.6 元** |

- **未做**：未实际打印、未收到实物；未取得供应商正式报价或文件预检；未验证商业可行性（闲鱼等）。
- **未知**：自相交（检测超时）；供应商是否接受当前壁厚；供应商对 OBJ 顶点色 / MTL+PNG 的解析口径
  （未宣称兼容）。
- PAC 公开建议：常规 ≥1.2 mm / 精细 ≥0.8 mm → S1.5 有 38.5% 表面积 <1.2 mm（预计会被提示薄壁）。
  WJP：不建议空心，<3 mm 会被标记；已算实心候选体积（90 mm ≈ 26.5 cm³ 包络），WJP 无可靠单价 → 不报价。
- 结构数字是**工程预筛，非 FEA、非安全认证**。

## Quick Start

```bash
git clone https://github.com/ronfe2/nightlab-004-objectarium
cd nightlab-004-objectarium

# 1) 博物馆（静态，无构建）
cd museum && python3 -m http.server 8080          # 打开 http://127.0.0.1:8080/

# 2) 成本筛查（仅筛查）
python3 tools/cost_estimate.py --volume 20.82 --size 90

# 3) 复现生成：需自备 FLiTo 源码与权重（本仓库不含）
export NL004_ROOT=/path/to/workdir FLITO_REPO=/path/to/ml-flito
python3 tools/preprocess_official.py --src-dir examples/inputs --out-root $NL004_ROOT/pre --ids "D03A=D03A.png"
python3 tools/generate_flito.py --ids D03A --model a --seed 20261227 --mesh-ids D03A \
        --pre-root $NL004_ROOT/pre --out-root $NL004_ROOT/assets
```

依赖：生成需 Apple Silicon Mac（MPS + MLX）；审计工具需 Python 3.11 + `numpy scipy trimesh open3d
pygltflib pillow matplotlib scikit-image xatlas manifold3d`。博物馆只需浏览器 WebGL。

## 仓库结构

```
README.md · README.zh-CN.md · LICENSE · THIRD_PARTY_NOTICES.md
docs/       实验总览 · 本地推理 · 重建质量 · 跨模型实验 · 可制造性 · 结构修复 · 局限 · 路线
museum/     独立 three.js 展馆（4 件原创，顶点色 GLB + 设计原图）
tools/      预处理 · FLiTo 驱动 · GLB 写出 · 审计 · R1 清理 · 结构/壁厚 · 成本 · OBJ/贴图导出 · PrusaSlicer 配置/切片/统计
examples/   12 张原创设计输入 · 总览图 · 2×2 对照 · 结构与颜色图
assets/     README 用图（全部是实验自有资产的真实渲染）
```

## Roadmap

见 [docs/roadmap.md](docs/roadmap.md)：接上 S1.5 两块独立浪花 → 按热力图处理关键薄壁 → 独立自相交检查 →
比较全彩尼龙/全彩树脂 → 取得真实报价与预检 → 决定首件样品 → 实物验收/摄影/闲鱼测试 → 之后再探索鲸鱼万年历与便签造景（目前只是想法）。

## 致谢

- **FLiTo**（Apple ML research）——单图 → 高斯 / SDF 网格模型，本项目的地基；仅本地使用，不再分发。
- **three.js**（MIT）前端；**trimesh / Open3D / manifold3d / xatlas** 几何工具；**PrusaSlicer** 切片；
  **bria-rmbg**（经 FLiTo）抠图。
- NightLab 系列姊妹项目：[nightlab-003-moodfm](https://github.com/ronfe2/nightlab-003-moodfm)。

## 许可

项目自有代码、文档与生成资产：**MIT**（见 `LICENSE`）。第三方组件仍归其各自许可（`THIRD_PARTY_NOTICES.md`）。
本仓库不包含任何模型权重。
