# clax-agent-model-manager
ClawX Agent 模型管理器 - 一个基于 Streamlit 的 Web 工具，用于管理多个 AI Agent 的模型配置。支持从 ClawX 配置自动读取 Agent 列表，支持多种 AI 提供商（OpenAI、Anthropic、SiliconFlow 等）。
# ClawX Agent 模型管理器

一个基于 Streamlit 的 Web 工具，用于管理多个 AI Agent 的模型配置。支持从 ClawX 配置自动读取 Agent 列表，支持多种 AI 提供商。

## 功能特点

- 🤖 **自动读取 Agent** - 从 ClawX 配置文件自动读取已部署的 Agent 列表
- 🔄 **实时同步** - Agent 简称和配置与 ClawX 保持同步
- 🌐 **多提供商支持** - 支持 OpenAI、Anthropic、SiliconFlow、DeepSeek、月之暗面等
- 💾 **配置持久化** - 保存 API Key 等配置，无需重复输入
- 📊 **可视化界面** - 简洁的 Web 界面，易于操作

## 支持的 AI 提供商

| 提供商 | Base URL | 默认模型 |
|--------|----------|----------|
| OpenAI | https://api.openai.com/v1 | gpt-4 |
| Anthropic | https://api.anthropic.com | claude-3-5-sonnet |
| SiliconFlow | https://api.siliconflow.cn/v1 | Pro/MiniMaxAI/MiniMax-M2.5 |
| DeepSeek | https://api.deepseek.com/v1 | deepseek-chat |
| 月之暗面 | https://api.moonshot.cn/v1 | moonshot-v1-8k |

## 安装依赖

```bash
pip install streamlit
运行
streamlit run agent_model_manager.py --server.port 8502
然后在浏览器打开 http://localhost:8502

使用方法
启动应用后，侧边栏会显示所有已配置的 Agent
选择要配置的 Agent
选择 AI 提供商
填写 API Key
点击"保存配置"
配置文件会保存在 agent_models_config.json 中。

注意事项
API Key 等敏感信息请妥善保管
配置文件已加入 .gitignore，不会提交到 Git
首次使用建议先在一个 Agent 上测试配置
License
MIT


---
