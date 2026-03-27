# 抖音短视频自动发布工具

本项目支持将原 MoneyPrinterV2 的 YouTube Shorts 功能适配到抖音平台，实现短视频的自动生成和发布。

## 功能概述

Douyin 模块自动完成以下工作流程：

1. **主题生成** - 根据设定的领域自动生成短视频主题创意
2. **脚本生成** - 使用 LLM 生成吸引人的短视频脚本
3. **元数据生成** - 自动生成标题、描述和话题标签
4. **AI 图片生成** - 根据脚本内容生成配套的 AI 图片
5. **语音合成** - 将脚本转换为语音 (TTS)
6. **视频合成** - 将图片、语音和背景音乐合成为完整视频
7. **自动上传** - 自动发布视频到抖音平台

## 配置说明

### 1. Chrome 浏览器配置

你需要配置一个已登录抖音账号的 Chrome 浏览器配置文件：

1. 打开 Chrome
2. 访问抖音并登录你的账号
3. 地址栏输入 `chrome://version`
4. 找到"个人资料路径"，这就是你的 Chrome 配置路径
   - 例如：`C:\Users\你的用户名\AppData\Local\Google\Chrome\User Data\Default`

### 2. 配置文件示例 (config.json)

```json
{
  "verbose": true,
  "headless": false,
  "ollama_base_url": "http://127.0.0.1:11434",
  "ollama_model": "qwen2.5:7b",
  "twitter_language": "中文",
  "nanobanana2_api_base_url": "https://generativelanguage.googleapis.com/v1beta",
  "nanobanana2_api_key": "你的 Gemini API Key",
  "nanobanana2_model": "gemini-3.1-flash-image-preview",
  "nanobanana2_aspect_ratio": "9:16",
  "threads": 2,
  "tts_voice": "Jasper",
  "font": "bold_font.ttf",
  "imagemagick_path": "C:\\Program Files\\ImageMagick-7.1.0-Q16\\magick.exe",
  "script_sentence_length": 4
}
```

### 3. 必填配置项

| 配置项 | 说明 |
|--------|------|
| `nanobanana2_api_key` | Gemini API Key，用于 AI 图片生成 |
| `ollama_base_url` | 本地 Ollama 服务地址 |
| `imagemagick_path` | ImageMagick 程序路径 |
| Chrome 配置路径 | 首次运行时会提示输入 |

## 使用方法

### 启动程序

```bash
cd MoneyPrinterV2-main
python src/main.py
```

### 操作流程

1. 选择菜单选项 `5. Douyin Short Video Automation`
2. 首次使用需要添加抖音账号：
   - 输入账号昵称
   - 输入 Chrome 配置文件夹路径（不是完整的 User Data 路径，只需到 User Data 这一级）
   - 输入账号领域（如：美食，科技、生活等）
   - 输入语言（直接回车默认中文）
3. 选择已配置的账号开始使用

### 功能选项

| 选项 | 功能 |
|------|------|
| 上传短视频 | 生成并上传一个新视频 |
| 查看所有视频 | 显示已上传的视频列表 |
| 设置定时任务 | 配置自动发布计划 |
| 返回 | 退出抖音模块 |

## 技术细节

### 视频规格

- **分辨率**: 1080 x 1920 (9:16 竖屏)
- **帧率**: 30 FPS
- **时长**: 根据语音长度自动调整
- **格式**: MP4

### 上传流程

使用 Selenium + Chrome 自动化浏览器操作：

1. 打开抖音创作者中心上传页面
2. 通过文件选择器上传视频
3. 自动填写标题和话题标签
4. 自动点击发布按钮

### 定时任务

支持设置定时发布：

- 每天一次
- 每天两次（上午10点、下午4点）
- 每天三次（上午8点、中午12点、下午6点）

## 注意事项

1. **账号安全**: 确保 Chrome 配置文件中保存了正确的抖音登录状态
2. **API 配额**: 注意 Gemini API 的使用配额限制
3. **内容规范**: 确保生成的视频内容符合抖音社区规范
4. **频率控制**: 建议设置合理的发布频率，避免被平台限制

## 与 YouTube 版本的对比

| 功能 | YouTube | Douyin |
|------|---------|--------|
| 浏览器 | Firefox | Chrome |
| 视频比例 | 9:16 | 9:16 |
| 上传方式 | Selenium | Selenium |
| 语言 | 英文为主 | 中文为主 |
| 元数据 | 标题 + 描述 | 标题 + 描述 + 话题标签 |
| 平台 | YouTube Shorts | 抖音 |

## 故障排除

### 上传失败

1. 检查 Chrome 配置路径是否正确
2. 确认抖音账号已登录（Chrome 中访问 www.douyin.com 验证）
3. 查看网络连接是否正常
4. 检查浏览器是否有弹窗阻止上传

### 图片生成失败

1. 确认 Gemini API Key 有效
2. 检查 API 配额是否用尽
3. 查看网络连接

### 视频合成失败

1. 确认 ImageMagick 已正确安装
2. 检查 fonts 文件夹中的字体文件
3. 确认 .mp 临时文件夹有写入权限
