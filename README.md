# doubao-skills

个人技能包仓库。技能按目录存放，每个技能自成一个可独立引用的单元。

## 技能清单

| 目录 | 说明 | 来源与授权 |
| --- | --- | --- |
| [`skills/koubo-video-pipeline`](skills/koubo-video-pipeline/) | 口播短视频流水线：文案改写 → 整条配音 → 波形转写字幕 → 分镜贴图（火柴人/扁平插画/实拍）→ 剪映草稿 → 质检交付。含**时效性清单**与可运行的兼容性自检脚本 | **原创**，MIT License |
| [`skills/jianying-editor`](skills/jianying-editor/) | 剪映（JianYing）AI 自动化剪辑 Skill，支持草稿生成、素材导入、字幕、配音、特效与导出 | **第三方项目镜像**，原作者 [luoluoluo22](https://github.com/luoluoluo22)，MIT License，v1.7.0 |

## 授权说明

- `skills/koubo-video-pipeline`：本站原创，MIT License，见 [LICENSE](LICENSE)。
- `skills/jianying-editor`：他人开源项目的版本归档，版权与署名权归原作者所有，本仓库**不主张任何著作权**。详见该目录下的 [NOTICE.md](skills/jianying-editor/NOTICE.md) 与 [LICENSE](skills/jianying-editor/LICENSE)。

根目录的 MIT 许可**只覆盖原创部分**，不覆盖 `skills/jianying-editor`。

## 这个仓库里最值得看的东西

`skills/koubo-video-pipeline/TIMELINESS.md` —— 剪映自动化最大的坑不在代码写法，而在「版本一升级就静默失效」。这份清单把每条依赖按 A/B/C/D 分级，标了核验日期、失效信号和复验方法，并明确写清：

> 剪映 6.0 起草稿加密 → 模板模式（读旧 `draft_content.json`）失效
> 剪映 7 起隐藏导出控件 → UI 自动化导出失效
> 只有「写明文草稿」这一项目前长期可靠

配套的 `scripts/check_env.py` 会读本机剪映的真实版本号，直接判定三项能力哪几项可用，不靠记忆判断兼容性。

## 目录约定

```
doubao-skills/
└── skills/
    ├── koubo-video-pipeline/   # 原创：口播视频流水线
    └── jianying-editor/        # 第三方镜像
```

新增技能时在 `skills/` 下建立同名目录，并把技能的 `SKILL.md` 放在该目录根部。
