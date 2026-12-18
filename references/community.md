# 从已测文件制作社区资料

读取 review.json 和实测包，对照控件、系统与用户反馈。保留原包字节。根据 joby-software-prd 的上架规范撰写 copy.json，完整示例见[剪映八语言文案和控件标注](../docs/examples/jianying/copy.json)。

- locales 必须含 zh_CN、zh_HK、en_US、ja_JP、de_DE、pt_PT、es_ES、ko_KR。每种给出名称、简短介绍、详细介绍。繁中自然本地化，品牌优先官方本地名称，保留 For 和机型原文。
- 简介讲软件、设备类型和核心价值，中文不超过 30 字，不堆型号或促销语。详细介绍用具体困扰开场，通俗说明操作方式，列出真实动作及效果、适用人群、安装与开始步骤。写明实测系统、键位方案、焦点和必要依赖。中文约 300 字，英文约 200 词，其余等义。逐列核实功能、限制与术语。
- subtitle 为一句简短收益，highlights 为同一页 1–3 个真实控件的页码（从 1 开始）、坐标和英文功能。顺序按工作流安排，优先同时展示按键与旋钮。英文图中文字使用可打印 ASCII，避免平台专属快捷键。核对实际映射，不能仅根据设备外观推断功能。
- 实机通过后取该版 review.json 的 sha256 作为 TESTED_SHA。脚本只验证文件一致性，测试结论必须来自用户。

```sh
python scripts/listing.py output/v1 copy.json output/community-v1 --tested TESTED_SHA
```

## 预设图库

按 joby-software-prd 的 uiux-spec §4.4 和 ulanzi-studio-kit 的 banner-profile-workflow 制作三张同风格英文图。首图左前景为真实设备，右侧为抽象软件面板。第二张展示机身特写及操作顺序。第三张将编号定位到同页控件，旁列功能。禁用适配软件官方 Logo、受保护的界面截图、带水印的素材及虚构硬件。

设备图取自 assets/devices。D200X 用 D200X_A045.png，D200H 用 _A044.png，D100N 用 Dialmini_D100N__I019.png，AU05 默认用 Vibe Key_AU05_I018A.png。D100H 和 Dial 共用 Dial_D100H.png，优先选择顶部三键和旋钮，其他控件只列预设坐标。所有标注均需对照实机复核。不要使用带水印的 JPG。需要替换正面图时，在 copy.json 新增 device 对象，如 `"device":{"path":"C:/images/device.png","points":{"0_0":[0.32,0.2]}}`。坐标从去透明边后左上角计算，分别除以图宽和图高。示例数值只演示格式，逐一测量高亮控件的中心。缺图时先交付已测包和文案草稿，标明待补项。

检查 banners/366x244 的详情页 PNG 和 banners/960x640 的高清 PNG，每套三张。按品牌、型号和序号命名。同一张图只按表单要求上传一个尺寸。检查原图与缩略图的裁切、锚点、文字溢出、主体比例和水印，底部 15% 不放关键信息，文字对比度至少 4.5:1。回读 listing.csv 确认三行八语言，核对包指纹。提交资料不含内部计划、用户路径、测试日志或账号信息。
