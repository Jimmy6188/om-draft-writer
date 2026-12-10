# om-draft-writer 跨工具挂载说明

正本：`F:\skills\om-draft-writer`（git 仓库）
项目包：各项目工作区下 `om-project/`（不进技能仓库，随项目走）

## 各 agent 工具挂载方式

| 工具 | 技能目录 | 挂载方式 | 实测状态（2026-12-09） |
|---|---|---|---|
| proma（全局） | `C:\Users\Administrator\.proma\default-skills\` | junction：`mklink /J <proma>\om-draft-writer F:\skills\om-draft-writer` | 已挂，指向正本 |
| proma（单工作区） | `C:\Users\Administrator\.proma\agent-workspaces\<ws>\skills\` | 同上 | 按需 |
| WorkBuddy（用户级 · 旧客户端） | `C:\Users\Administrator\.workbuddy\skills\` | 同上 | 已挂，但经 magpie 库中转：`-> .config\magpie\library\skills\om-draft-writer`，该路径再指向正本 |
| WorkBuddy（用户级 · 当前） | `C:\Users\Administrator\.workbuddypro\skills\` | 同上 | 已挂，指向正本 |
| zcode | 暂未确认技能目录，暂不挂载 | — | 未挂 |

### 两个 WorkBuddy 技能目录并存

当前机器上 `.workbuddy\skills\` 与 `.workbuddypro\skills\` 同时存在，各挂了一份 om-draft-writer。
实测三处挂载最终指向同一份文件（`SKILL.md` 的 md5 与 inode 均一致），因此不会产生版本分叉：

```
.workbuddypro\skills\om-draft-writer  ─┐
.proma\default-skills\om-draft-writer ─┼─> F:\skills\om-draft-writer（正本，git）
.workbuddy\skills\om-draft-writer ─────┘
        └─> .config\magpie\library\skills\om-draft-writer ─> 正本
```

**新增技能时优先挂 `.workbuddypro\skills\`**（当前客户端实际加载的目录）；
`.workbuddy\skills\` 是旧客户端目录，其中的技能由 magpie 库管理，不要在里面新建技能。

## 新工作区/新工具接入步骤

1. 确认该工具的技能目录（找已有的其他技能所在目录）。
2. 管理员不需要，普通 cmd：`mklink /J "<技能目录>\om-draft-writer" "F:\skills\om-draft-writer"`。
3. 该工具新会话中验证技能可被语义匹配触发。
4. 更新本表（含实测状态列）。

## 同步约定

- 技能改动只在正本 `F:\skills\om-draft-writer` 进行，junction 即时生效，无需同步脚本。
- 三处挂载同源（已实测 md5 与 inode 一致），改正本即全部生效。
- 原始 proma 技能 `utv-om-section-writer`（qj-utv 工作区）保留只读存档，不再演进。
- git 提交在正本目录操作；推 GitHub 备份时用 gh CLI（Jimmy6188）。
