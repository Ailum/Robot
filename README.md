# AI 智能聊天助手

一个基于 Streamlit 的高级美化版 AI 聊天网站项目。

## 项目功能

- 支持 ChatTongyi / DeepSeek 两种模型服务商
- 支持多轮对话
- 支持流式输出
- 支持系统提示词切换
- 支持角色预设
- 支持导出聊天记录
- 支持高级美化界面

## 项目结构

```text
ai_chat_project/
├── app.py                # 主程序入口
├── common.py             # 封装大模型调用逻辑
├── .env.example          # API Key 配置示例
├── requirements.txt      # 依赖文件
├── README.md             # 项目说明
└── run.bat               # Windows 一键启动脚本
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 启动项目

```bash
streamlit run app.py
```

或者 Windows 下直接双击：

```bash
run.bat
```

## 使用说明

1. 启动后浏览器会自动打开页面。
2. 左侧选择模型服务商。
3. 输入你自己的 API Key，也可以点击“保存当前 API Key”写入本地 `.env`。
4. 选择模型和角色风格。
5. 在底部输入框中开始聊天。

## API Key 本地保存

首次输入 API Key 后，点击侧边栏的“保存当前 API Key”，程序会把 Key 保存到本地 `.env` 文件，下次启动会自动读取。

你也可以复制 `.env.example` 为 `.env`，然后手动填写：

```env
DASHSCOPE_API_KEY="你的阿里云百炼 DashScope API Key"
DEEPSEEK_API_KEY="你的 DeepSeek API Key"
```

`.env` 已被 `.gitignore` 排除，不会上传到 GitHub。

## 注意事项

- `ChatTongyi` 需要阿里云 DashScope 的 API Key。
- `DeepSeek` 需要 DeepSeek 官方 API Key。
- 如果提示调用失败，请优先检查：
  - API Key 是否正确
  - 网络是否正常
  - 所选模型是否可用

## 适合场景

- Python 课程作业
- AI 网站展示
- 期末项目答辩
- Streamlit 入门练习
