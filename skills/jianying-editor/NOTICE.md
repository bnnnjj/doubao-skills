# NOTICE / 来源与版权说明

本目录内容**并非本仓库作者的原创作品**。

- **原项目**：`jianying-editor-skill`
- **原作者**：luoluoluo22（<https://github.com/luoluoluo22>）
- **原始地址**：<https://github.com/luoluoluo22/jianying-editor-skill>（当前已无法访问）
- **归档版本**：v1.7.0
- **开源协议**：MIT License（见同目录 `LICENSE`，版权声明为 `Copyright (c) 2026 luoluoluo22`）
- **社区延续版**：<https://github.com/harveyzhang/jianying-editor-skill>（v1.8.1，含原作者署名说明）

## 本仓库做了什么

仅做归档留存，改动限于以下几点，不涉及功能代码：

1. 移除 `assets/artistEffect/`：该目录是从剪映本地缓存复制的官方特效资源（`.prefab`、`.xshader`、`.texture` 等），版权归字节跳动/剪映所有，不属于本项目源码。按本项目 `rules/text.md` 的说明，使用者可自行从本地剪映缓存中复制生成。
2. 移除 `docs/images/donate/` 及 README 中的“打赏支持”段落：原图是原作者的个人收款码，不应由本仓库代为展示。
3. 在 README 顶部补充来源说明，在根目录补充仓库说明。
4. 清理 `__pycache__`、`*.pyc` 等编译缓存。

## 底层依赖

本项目内嵌并二次开发了 [pyJianYingDraft](https://github.com/GuanYixuan/pyJianYingDraft)（作者 GuanYixuan 管奕轩），遵循 Apache License 2.0，许可文本见 `scripts/vendor/pyJianYingDraft/LICENSE`。

## 如果你要使用这个技能

建议直接使用社区延续版以获得 v1.8.x 的修复（跨平台 ffprobe 兜底、Windows UTF-8 输出等）。本归档仅供版本留存与回溯。
