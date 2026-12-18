# Ulanzi Studio 预设助手

告诉 AI 你使用的软件、Ulanzi 设备和操作系统，`ulanzi-profile-skill` 会把常用快捷键分配到按键和旋钮，生成一份可导入 Ulanzi Studio 的 `.ulanziDeckProfile` 文件。实机试用通过后，还可以继续准备社区投稿所需的八语言文案和 Banner。

## 从一句话到一套预设

> 我用 Windows 版剪映专业版（Jianying Pro）和 D200X 剪视频。请把逐帧定位、跳转切点和时间线缩放分配给三个旋钮，给分割片段留一个按键，生成预设并导入试用。

```mermaid
flowchart TD
    request["你描述软件、设备、系统和常用操作"] --> check["AI 核对快捷键和设备布局"]
    check --> layout["AI 分配按键和旋钮，制作图标"]
    layout --> build["生成并校验 .ulanziDeckProfile 文件"]
    build --> importFile["在 Ulanzi Studio 导入并切换到新预设"]
    importFile --> test{"在目标软件中实机试用<br/>操作符合预期吗？"}
    test -->|需要调整| revise["你反馈具体问题，AI 保留原版并调整映射"]
    revise --> layout
    test -->|测试通过| share{"想分享到社区吗？"}
    share -->|仅自用| keep(["保留当前预设，开始使用"])
    share -->|准备投稿| prepare["AI 核对实测版本，生成八语言文案和三张 Banner"]
    prepare --> submit(["你在社区上传预设和素材，预览并提交"])
```

## 实测示例 · Jianying Pro × D200X

这套[剪映时间线剪辑预设](docs/examples/jianying/plan.json)已在 Windows 版剪映专业版 11.4.1 上实测。单页包含 **15 个按键、3 个旋钮，共 24 项操作**。下图是用这套预设制作的社区图库。

| 软件与设备 | 设备特写 | 控件映射 |
| --- | --- | --- |
| ![Jianying Pro 与 D200X](docs/images/jianying_pro_d200x_banner_01.png) | ![D200X 剪辑按键和旋钮特写](docs/images/jianying_pro_d200x_banner_02.png) | ![逐帧定位、分割片段与缩放时间线的控件位置](docs/images/jianying_pro_d200x_banner_03.png) |

| 旋钮 | 左转 | 右转 | 按下 |
| --- | --- | --- | --- |
| 左侧 | 上一帧 | 下一帧 | 播放或暂停 |
| 中间 | 上一个切点 | 下一个切点 | 添加标记 |
| 右侧 | 缩小时间线 | 放大时间线 | 显示完整时间线 |

## 快速开始

### 1. 把仓库链接发给 AI

在 Claude、ChatGPT、豆包工作、WorkBuddy、Grok Build、Codex 等 Agent 中，复制下面这段话发送给 AI。

```text
请帮我安装 Ulanzi Studio 预设助手，并检查它能否正常使用。
https://github.com/UlanziTechnology/ulanzi-profile-skill
```

能访问 GitHub、安装自定义 Skill 并运行脚本的 Agent 可以代你完成安装和依赖检查。按提示确认所需权限即可。具体能力取决于客户端版本和工作区设置。

<details>
<summary>无法从链接安装？展开查看手动导入方法</summary>

打开 [GitHub 仓库](https://github.com/UlanziTechnology/ulanzi-profile-skill)，选择 **Code → Download ZIP**。

- [Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) 可在技能设置中上传包含 Skill 文件夹的 ZIP，随后启用该技能。
- [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) 若已开放技能上传，可在 **Skills → Add → Upload from your computer** 中按页面提示导入。
- 使用其他支持本地技能目录的 Agent 时，解压仓库，将包含 [SKILL.md](SKILL.md) 的文件夹命名为 `ulanzi-profile-skill`，保留 `agents/`、`assets/`、`references/` 和 `scripts/`，再放入该 Agent 的技能目录。

使用 Codex 时，可将文件放在以下位置，然后打开新会话。

- Windows — `%USERPROFILE%\.agents\skills\ulanzi-profile-skill\SKILL.md`
- macOS — `~/.agents/skills/ulanzi-profile-skill/SKILL.md`

脚本需要 Python 3.10 或更高版本。在助手运行脚本的 Python 环境中安装 Pillow。

```sh
python -m pip install "Pillow>=10.1"
```

</details>

只生成文件时可以先不连接设备。要在本机试用，请安装 Ulanzi Studio 并确认软件能识别目标设备。若 AI 在云端运行，下载生成的预设文件后，在电脑上用 Studio 导入。

### 2. 描述你的工作流

安装后，直接告诉 AI 你使用的软件、设备和操作系统。使用自定义快捷键时，附上键位表或截图，方便助手按实际设置分配控件。

> 我用 Windows 版剪映专业版和 D200X 剪口播。请按我上传的快捷键表配置单页预设，把分割键放在第二排中间，方便逐帧定位后直接切开片段。

当前支持系统快捷键、旋钮左转／右转／按下，以及 D200X 多页切换。插件专属动作、复杂宏和动态状态反馈尚未支持。

### 3. 导入、试用和调整

1. 需要本机试用时，助手会请求 Ulanzi Studio 打开生成的文件。在 Studio 中确认设备型号和预设名称，完成导入并切换到新预设。
2. 打开目标软件的临时项目，让编辑区域获得焦点。逐个测试按键、旋钮方向、按压动作和翻页。
3. 遇到问题，告诉助手具体控件、预期效果和实际表现。助手会保留原版，生成新版本供复测。

试用剪映示例时，在临时项目中选中片段，转动左旋钮找到目标帧，按第二排中间的 **CUT** 键分割，再转动中间旋钮检查切点。想调整手感时，可以这样反馈。

> 我习惯向右转动右侧旋钮缩小时间线。请交换这个旋钮左右旋转的功能，保留按下显示完整时间线，其他控件不动。

如果 Studio 没有弹出导入窗口，或双击文件打开了解压软件，请直接在 Studio 中使用导入功能选择 `.ulanziDeckProfile` 文件。**发起打开请求后，仍需在 Studio 和设备上确认实际效果。**

## 支持的设备

下表列出当前生成器可配置的控件数量。实际兼容性需结合 Studio 版本和设备验证。

| 型号 | 单页可配置按键 | 旋钮 | 内置 Banner 设备图 |
| --- | ---: | ---: | --- |
| D200X | 15 | 3 | 有 |
| D200H | 13 | 0 | 有 |
| D100H | 8 | 1 | 有 |
| AU05 | 3 | 1 | 有 |
| D100N | 1 | 1 | 有 |
| Dial | 7 | 1 | 有 |

D200X 多页模式下，每页预留两个翻页键，可分配 13 个普通按键。其他机型目前支持单页。详细坐标见[设备布局说明](references/layout.md)。

## 准备社区投稿

确认当前版本实机测试通过后，在同一会话中继续。

> 这版已经在设备上测试通过。请用这份预设准备社区投稿资料，包括八语言名称、简短介绍、详细介绍和三张带设备图的 Banner。

| 交付文件 | 用途 |
| --- | --- |
| `*.ulanziDeckProfile` | 经用户实测的预设文件 |
| `listing.csv` | 简体中文、繁体中文、英语、日语、德语、葡萄牙语、西班牙语和韩语的名称与介绍 |
| `banners/366x244/` | 三张社区图库 PNG |
| `banners/960x640/` | 同一组三张图的高清版本 |

六款设备均可使用内置设备图。D100H 与 Dial 共用正面图，图中无法定位的控件会在功能列表中显示预设坐标。若在 Studio 内手动修改了预设，请重新导出最终测试通过的文件，再用它制作资料。

登录 [Ulanzi Studio 社区投稿网站](https://ugc.ulanzistudio.cn/)，按页面要求选择设备和类别，填写文案，上传预设及对应尺寸的图片，预览后自行提交。Skill 不会自动投稿。

## 本地运行脚本

日常使用只需对话。想验证打包流程或自行调整映射时，可在仓库根目录运行以下命令。每次生成都要使用尚不存在的输出目录，以保留之前的版本。

### 生成示例预设

```sh
python scripts/profile.py docs/examples/jianying/plan.json output/v1
```

生成的 `output/v1/D200X_win.ulanziDeckProfile` 可用于 Windows 版剪映专业版试用。同目录的 `review.json` 记录设备型号、控件映射和文件 SHA-256，供后续核对版本。

如需在 Windows 本机生成并请求 Studio 打开示例，运行以下命令。

```sh
python scripts/profile.py docs/examples/jianying/plan.json output/v2 --studio
```

### 整理上架资料

仓库提供了[剪映八语言文案与控件标注](docs/examples/jianying/copy.json)。若修改过映射，请按[社区资料规范](references/community.md)同步更新文案和标注。以下命令以实测通过的 `output/v1` 为例，将 `TESTED_SHA` 替换为该版本 `review.json` 中的 `sha256` 值。

```sh
python scripts/listing.py output/v1 docs/examples/jianying/copy.json output/community-v1 --tested TESTED_SHA
```

脚本核对预设文件指纹、文案字段和控件坐标，输出 CSV、两套 Banner 和原预设副本。指纹用于确认文件未变更，实机测试结论由用户提供。
