# 预设输入与设备坐标

按 [剪映示例](../docs/examples/jianying/plan.json) 的字段生成。model 区分大小写，os 为 win 或 mac。name 用能在 Studio 里辨认的软件、场景和版本。badge 与控件图标缩写为 1–4 个可打印 ASCII 非空格字符，优先用短英文，如 CUT、ZOOM。显示名用简短原文。

每个 controls 项依次为坐标、显示名、图标缩写、绑定。普通键绑定一个快捷键字符串。旋钮绑定对象仅写有依据的 rotate_left、rotate_right、press。坐标从左上 0_0 开始，列在前，行在后。只填需要的控件。

| model | 可用按键 | 旋钮 |
|---|---|---|
| D200H | 前两行各 5 键，第三行 0_2 至 2_2 | 无 |
| D200X | 同 D200H，另有 0_3、1_3 | 2_3、3_3、4_3 |
| D100H | 3×3 除 0_2 | 0_2 |
| AU05 | 0_0、0_1、0_2 | 0_3 |
| D100N | 0_0 | 0_1 |
| Dial | 3×3 除 0_2、2_2 | 0_2 |

D200X 多页时脚本自动保留 0_3、1_3，按需加入上一页和下一页。其余机型先选单页高频动作。超出容量时说明舍取，不静默丢弃必选功能。仅接受表中机型。

Windows 组合键如 Ctrl+Shift+S，特殊键参考 assets/hotkey/win/zh_CN.json。macOS 按空格分隔，修饰键按实机导出拼写，勿直接用 Windows 键替换。脚本按 Ulanzi-Profile-Agent/web/locale/hotkey 的词表转换特殊键。可选 translations 为原始名称到语言代码和值的嵌套对象，中文简体为源。未提供时非源显示名翻译留空，社区八语文案单独生成。

格式依据 Ulanzi-Profile-Agent/web/app.js 的 buildProfile。文件头为 #Version: 2 加 LF，后接 ZIP。唯一根目录 UUID.ulanziProfile 内有 manifest.json、profile.png、translator.json 和 Profiles/<页 UUID>/manifest.json、Images。D 系列前三项用该生成器的可用槽，其他布局取自 Studio defProfile 出厂包已配置的坐标，可能只覆盖部分控件。Device.UUID 沿用参考生成器样例值，导入匹配需实机确认。
