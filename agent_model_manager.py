#!/usr/bin/env python3
"""
ClawX Agent 模型管理器 - Web版本
用于管理6个Agent的模型切换，支持自定义API配置
"""
import streamlit as st
import json
import os
from datetime import datetime

# 配置文件路径
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "agent_models_config.json")
OPENCLAW_CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "openclaw.json")

def load_openclaw_agents():
    """读取ClawX配置，获取实际部署的agent列表和简称"""
    if os.path.exists(OPENCLAW_CONFIG_FILE):
        try:
            with open(OPENCLAW_CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
            agents_list = config.get('agents', {}).get('list', [])
            return agents_list
        except:
            return []
    return []

# 默认模型配置模板
DEFAULT_PROVIDERS = {
    "OpenAI": {
        "base_url": "https://api.openai.com/v1",
        "model_id": "gpt-4",
        "api_key": ""
    },
    "Anthropic": {
        "base_url": "https://api.anthropic.com",
        "model_id": "claude-3-5-sonnet-20241022",
        "api_key": ""
    },
    "Moonshot（月之暗面）": {
        "base_url": "https://api.moonshot.cn/v1",
        "model_id": "moonshot-v1-8k",
        "api_key": ""
    },
    "DeepSeek": {
        "base_url": "https://api.deepseek.com/v1",
        "model_id": "deepseek-chat",
        "api_key": ""
    },
    "硅基流动（SiliconFlow）": {
        "base_url": "https://api.siliconflow.cn/v1",
        "model_id": "Pro/DeepSeek-Text",
        "api_key": ""
    },
    "本地部署": {
        "base_url": "http://localhost:8000/v1",
        "model_id": "qwen2.5",
        "api_key": "not-needed"
    }
}

def load_config():
    """加载配置文件"""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_config(agents):
    """保存配置文件"""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(agents, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        st.error(f"保存配置失败: {e}")
        return False

def init_agents():
    """从ClawX配置读取实际部署的Agent"""
    default_provider = "硅基流动（SiliconFlow）"
    agents = {}
    
    # 读取ClawX中配置的agent
    openclaw_agents = load_openclaw_agents()
    
    if openclaw_agents:
        # 使用ClawX中配置的agent
        for oc_agent in openclaw_agents:
            agent_id = oc_agent.get('id', '')
            agent_name = oc_agent.get('name', agent_id)
            
            # 读取已保存的配置（如果存在）
            saved_agents = load_config()
            if agent_id in saved_agents:
                agents[agent_id] = saved_agents[agent_id]
            else:
                agents[agent_id] = {
                    "name": agent_name,
                    "provider": default_provider,
                    "base_url": DEFAULT_PROVIDERS[default_provider]["base_url"],
                    "model_id": DEFAULT_PROVIDERS[default_provider]["model_id"],
                    "api_key": "",
                    "status": "未配置"
                }
    else:
        # 降级：使用默认的Agent_1到Agent_6
        for i in range(1, 7):
            agents[f"Agent_{i}"] = {
                "name": f"Agent_{i}",
                "provider": default_provider,
                "base_url": DEFAULT_PROVIDERS[default_provider]["base_url"],
                "model_id": DEFAULT_PROVIDERS[default_provider]["model_id"],
                "api_key": "",
                "status": "未配置"
            }
    
    return agents

# Streamlit页面配置
st.set_page_config(
    page_title="ClawX Agent 模型管理器",
    page_icon="🎯",
    layout="wide"
)

# 页面标题
st.title("🎯 ClawX Agent 模型管理器")
st.markdown("---")

# 加载配置 - 每次都从ClawX读取最新列表，然后合并已保存的配置
if 'agents' not in st.session_state:
    # 先读取最新的ClawX配置
    fresh_agents = init_agents()
    # 再读取已保存的配置（API Key等）
    saved_agents = load_config()
    # 合并：使用ClawX的列表，但保留已保存的API Key等
    for agent_id in fresh_agents:
        if agent_id in saved_agents:
            # 保留已保存的API Key等敏感信息
            fresh_agents[agent_id]['api_key'] = saved_agents[agent_id].get('api_key', '')
            fresh_agents[agent_id]['status'] = saved_agents[agent_id].get('status', '未配置')
    st.session_state.agents = fresh_agents

# 侧边栏 - Agent选择
st.sidebar.header("🤖 Agent 列表")

# 显示所有Agent（使用简称）
agent_names = [f"{aid} ({acfg.get('name', aid)})" for aid, acfg in st.session_state.agents.items()]
selected_agent_display = st.sidebar.selectbox("选择Agent", agent_names)

if selected_agent_display:
    # 解析agent_id（格式：agent-2 (狐狸) 或 Agent_1 (Agent)）
    selected_agent_id = selected_agent_display.split(" (")[0]
    current_config = st.session_state.agents[selected_agent_id]

# 主界面 - 配置表单
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📝 模型配置")
    
    # 选择服务商
    provider = st.selectbox(
        "选择服务商",
        list(DEFAULT_PROVIDERS.keys()),
        index=list(DEFAULT_PROVIDERS.keys()).index(current_config.get('provider', '硅基流动（SiliconFlow）')) if current_config.get('provider') in DEFAULT_PROVIDERS else 4
    )
    
    # 根据选择填充默认值
    default_config = DEFAULT_PROVIDERS.get(provider, {})
    
    # Base URL
    base_url = st.text_input(
        "基础连接 (Base URL)",
        value=current_config.get('base_url', default_config.get('base_url', ''))
    )
    
    # Model ID
    model_id = st.text_input(
        "模型ID",
        value=current_config.get('model_id', default_config.get('model_id', ''))
    )
    
    # API Key
    api_key = st.text_input(
        "API Key",
        value=current_config.get('api_key', ''),
        type="password"
    )
    
    # Agent名称
    agent_name = st.text_input("Agent名称", value=current_config.get('name', selected_agent_id))

with col2:
    st.subheader("ℹ️ 当前状态")
    
    # 显示状态
    status = "已配置" if api_key else "未配置"
    st.info(f"状态: {status}")
    st.info(f"服务商: {provider}")
    st.info(f"模型: {model_id}")
    
    # 操作按钮
    st.markdown("### 操作")
    
    if st.button("💾 保存配置", type="primary", use_container_width=True):
        st.session_state.agents[selected_agent_id] = {
            "name": agent_name,
            "provider": provider,
            "base_url": base_url,
            "model_id": model_id,
            "api_key": api_key,
            "status": "已配置" if api_key else "未配置",
            "last_update": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        if save_config(st.session_state.agents):
            st.success("✅ 配置已保存！")
            st.rerun()
    
    if st.button("🔄 切换模型", use_container_width=True):
        if api_key:
            st.success(f"✅ 已为 {agent_name} 切换到 {provider} - {model_id}")
        else:
            st.warning("请先配置API Key")
    
    if st.button("🧪 测试连接", use_container_width=True):
        if not base_url or not api_key:
            st.error("请填写完整配置信息")
        else:
            with st.spinner("正在测试连接..."):
                try:
                    import urllib.request
                    import urllib.error
                    
                    url = f"{base_url}/models"
                    req = urllib.request.Request(url)
                    req.add_header("Authorization", f"Bearer {api_key}")
                    
                    response = urllib.request.urlopen(req, timeout=10)
                    if response.status == 200:
                        st.success("✅ 连接测试成功！")
                    else:
                        st.warning(f"连接返回: {response.status}")
                except Exception as e:
                    st.error(f"❌ 连接失败: {str(e)}")

# 底部 - 快捷操作和Agent列表
st.markdown("---")
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("⚡ 快捷操作")
    
    if st.button("📤 导出配置", use_container_width=True):
        st.download_button(
            label="下载配置文件",
            data=json.dumps(st.session_state.agents, ensure_ascii=False, indent=2),
            file_name="agent_models_config.json",
            mime="application/json"
        )
    
    uploaded_file = st.file_uploader("📥 导入配置", type="json")
    if uploaded_file is not None:
        try:
            imported_agents = json.load(uploaded_file)
            st.session_state.agents = imported_agents
            save_config(st.session_state.agents)
            st.success("✅ 配置已导入！")
            st.rerun()
        except Exception as e:
            st.error(f"导入失败: {e}")
    
    if st.button("🔁 应用到所有Agent", use_container_width=True):
        for agent_id in st.session_state.agents:
            st.session_state.agents[agent_id]["provider"] = provider
            st.session_state.agents[agent_id]["base_url"] = base_url
            st.session_state.agents[agent_id]["model_id"] = model_id
            st.session_state.agents[agent_id]["status"] = "已配置" if api_key else "未配置"
        save_config(st.session_state.agents)
        st.success("✅ 已应用到所有Agent！")
        st.rerun()
    
    if st.button("🔙 重置为默认", use_container_width=True):
        st.session_state.agents = init_agents()
        save_config(st.session_state.agents)
        st.success("✅ 已重置为默认配置！")
        st.rerun()

with col2:
    st.subheader("📋 Agent 状态一览")
    
    # 显示所有Agent状态
    for agent_id, config in st.session_state.agents.items():
        status_icon = "✅" if config.get('status') == "已配置" else "❌"
        st.write(f"{status_icon} **{config.get('name', agent_id)}** - {config.get('provider', '未配置')} - {config.get('model_id', '-')}")

# 在侧边栏显示帮助信息
st.sidebar.markdown("---")
st.sidebar.markdown("""
### 📖 使用说明

1. 从左侧选择要配置的Agent
2. 选择服务商（或自定义）
3. 填写API配置信息
4. 点击"保存配置"
5. 可使用"测试连接"验证

### 🏷️ 支持的服务商

- OpenAI (GPT-4)
- Anthropic (Claude)
- 月之暗面 (Moonshot)
- DeepSeek
- 硅基流动 (SiliconFlow)
- 本地部署
""")

# 运行提示
if __name__ == "__main__":
    st.info("💡 请使用以下命令运行:\n\n```bash\nstreamlit run agent_model_manager.py --server.port 8502\n```")