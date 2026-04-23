from openai import OpenAI
from common import get_llm_response
from pathlib import Path
import os
import streamlit as st


ENV_FILE = Path(__file__).with_name(".env")
API_KEY_ENV_NAMES = {
    "ChatTongyi": "DASHSCOPE_API_KEY",
    "DeepSeek": "DEEPSEEK_API_KEY",
}


st.set_page_config(
    page_title="AI 智能聊天助手",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


def local_css():
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #eef2ff 0%, #f8fafc 50%, #ecfeff 100%);
    }

    .main-title {
        font-size: 40px;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 8px;
    }

    .sub-title {
        font-size: 16px;
        color: #475569;
        margin-bottom: 25px;
    }

    .glass-card {
        background: rgba(255, 255, 255, 0.72);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.5);
        padding: 22px;
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
        margin-bottom: 20px;
    }

    .info-card {
        background: white;
        border-radius: 18px;
        padding: 18px;
        box-shadow: 0 6px 18px rgba(0,0,0,0.06);
        border: 1px solid #e2e8f0;
        text-align: center;
    }

    .info-title {
        font-size: 14px;
        color: #64748b;
        margin-bottom: 8px;
    }

    .info-value {
        font-size: 22px;
        font-weight: 700;
        color: #0f172a;
        word-break: break-word;
    }

    .stButton > button {
        width: 100%;
        border-radius: 14px;
        border: none;
        background: linear-gradient(90deg, #4f46e5, #06b6d4);
        color: white;
        font-weight: 700;
        padding: 12px 16px;
    }

    .stDownloadButton > button {
        width: 100%;
        border-radius: 14px;
        border: none;
        background: linear-gradient(90deg, #0ea5e9, #14b8a6);
        color: white;
        font-weight: 700;
        padding: 12px 16px;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #e0f2fe 0%, #eef2ff 52%, #f8fafc 100%);
        border-right: 1px solid #cbd5e1;
    }

    section[data-testid="stSidebar"] * {
        color: #0f172a !important;
    }

    section[data-testid="stSidebar"] div[data-baseweb="select"] *,
    section[data-testid="stSidebar"] div[data-baseweb="input"] *,
    section[data-testid="stSidebar"] textarea,
    section[data-testid="stSidebar"] textarea *,
    div[data-baseweb="popover"] * {
        color: #0f172a !important;
    }

    section[data-testid="stSidebar"] div[data-baseweb="select"] > div,
    section[data-testid="stSidebar"] div[data-baseweb="input"] > div,
    section[data-testid="stSidebar"] textarea {
        background-color: #ffffff !important;
        border-color: #cbd5e1 !important;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.06);
    }

    section[data-testid="stSidebar"] div[data-baseweb="select"] svg {
        fill: #0f172a !important;
    }

    div[data-testid="stChatMessage"] {
        border-radius: 18px;
        padding: 8px;
    }

    .footer-note {
        text-align: center;
        color: #64748b;
        font-size: 13px;
        margin-top: 20px;
        margin-bottom: 10px;
    }
    </style>
    """, unsafe_allow_html=True)


def get_answer(client, question: str, history: list, model_name: str, system_prompt: str, temperature: float):
    stream = get_llm_response(
        client,
        model=model_name,
        history=history,
        user_prompt=question,
        system_prompt=system_prompt,
        temperature=temperature,
        stream=True
    )

    for chunk in stream:
        try:
            yield chunk.choices[0].delta.content or ''
        except Exception:
            yield ''


def load_local_env() -> dict:
    if not ENV_FILE.exists():
        return {}

    values = {}
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            values[key] = value

    return values


def save_local_env_value(key: str, value: str) -> None:
    lines = []
    found = False

    if ENV_FILE.exists():
        lines = ENV_FILE.read_text(encoding="utf-8").splitlines()

    safe_value = value.replace("\\", "\\\\").replace('"', '\\"')
    new_line = f'{key}="{safe_value}"'

    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith(f"{key}="):
            lines[index] = new_line
            found = True
            break

    if not found:
        lines.append(new_line)

    ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ[key] = value


def format_api_error(api_vendor: str, error: Exception) -> str:
    error_text = str(error)

    if "Insufficient Balance" in error_text or "402" in error_text:
        if api_vendor == "DeepSeek":
            return "调用失败：DeepSeek 账户余额不足。请到 DeepSeek 开放平台充值或更换有余额的 API Key 后再试。"
        if api_vendor == "ChatTongyi":
            return "调用失败：阿里云百炼 DashScope 账户余额不足或额度不可用。请检查账户余额、免费额度或更换 API Key 后再试。"
        return "调用失败：当前模型服务账户余额不足，请充值或更换 API Key 后再试。"

    if "401" in error_text or "Unauthorized" in error_text:
        return "调用失败：API Key 无效或没有权限，请检查左侧输入的 API Key 是否正确。"

    if "429" in error_text or "rate limit" in error_text.lower():
        return "调用失败：请求过于频繁或额度受限，请稍后再试。"

    return f"调用失败：{error_text}"


def export_chat(messages):
    lines = []
    for msg in messages:
        role = "用户" if msg["role"] == "user" else "助手"
        lines.append(f"{role}：{msg['content']}")
    return "\n\n".join(lines)


local_css()

if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "assistant", "content": "你好呀，我是你的 AI 智能助手，很高兴见到你！✨"}
    ]

if "system_prompt" not in st.session_state:
    st.session_state["system_prompt"] = "你是一个专业、耐心、表达清晰的中文AI助手。"

with st.sidebar:
    st.markdown("## ⚙️ 控制台")

    api_vendor = st.radio(
        "选择模型服务商",
        ["ChatTongyi", "DeepSeek"]
    )

    if api_vendor == "ChatTongyi":
        base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
        model_options = ["qwen-plus", "qwen-max", "qwen-turbo", "qwen3-max"]
    else:
        base_url = "https://api.deepseek.com"
        model_options = ["deepseek-chat", "deepseek-reasoner"]

    model_name = st.selectbox("选择模型", model_options)

    local_env = load_local_env()
    api_key_env_name = API_KEY_ENV_NAMES[api_vendor]
    saved_api_key = os.getenv(api_key_env_name) or local_env.get(api_key_env_name, "")
    api_key = st.text_input(
        f"输入 API Key（{api_key_env_name}）",
        value=saved_api_key,
        type="password"
    )

    if saved_api_key:
        st.caption("已从本地配置自动读取 API Key。")

    if st.button("💾 保存当前 API Key"):
        if api_key:
            save_local_env_value(api_key_env_name, api_key)
            st.success("已保存到本地 .env，下次启动会自动读取。")
        else:
            st.warning("请先输入 API Key，再保存。")

    temperature = st.slider(
        "回答创造性",
        min_value=0.0,
        max_value=1.5,
        value=0.7,
        step=0.1
    )

    role_preset = st.selectbox(
        "助手角色风格",
        ["通用助手", "学习辅导", "Java面试官", "代码助手", "论文润色"]
    )

    preset_map = {
        "通用助手": "你是一个专业、耐心、表达清晰的中文AI助手。",
        "学习辅导": "你是一个擅长循序渐进讲解知识点的学习辅导老师，回答要通俗、清楚、结构化。",
        "Java面试官": "你是一个专业的Java后端面试官，擅长提问、追问，并指出回答中的问题。",
        "代码助手": "你是一个经验丰富的编程助手，擅长调试代码、解释报错、优化实现。",
        "论文润色": "你是一个中文写作与论文表达优化助手，擅长润色、规范表达与结构调整。"
    }

    st.session_state["system_prompt"] = st.text_area(
        "系统提示词",
        value=preset_map[role_preset],
        height=140
    )

    if st.button("🗑 清空聊天记录"):
        st.session_state["messages"] = [
            {"role": "assistant", "content": "聊天记录已经清空啦，我们重新开始吧！"}
        ]
        st.rerun()

    chat_text = export_chat(st.session_state["messages"])
    st.download_button(
        label="📥 导出聊天记录",
        data=chat_text,
        file_name="chat_history.txt",
        mime="text/plain"
    )

st.markdown('<div class="main-title">🤖 AI 智能聊天助手</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-title">高级美化版 · 支持多轮对话、流式输出、聊天导出、角色切换</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="info-card">
        <div class="info-title">当前服务商</div>
        <div class="info-value">{api_vendor}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="info-card">
        <div class="info-title">当前模型</div>
        <div class="info-value">{model_name}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="info-card">
        <div class="info-title">对话条数</div>
        <div class="info-value">{len(st.session_state['messages'])}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="glass-card">', unsafe_allow_html=True)
st.markdown("### 💬 聊天窗口")

if not api_key:
    st.warning("请先在左侧输入 API Key，再开始使用。")
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

try:
    client = OpenAI(base_url=base_url, api_key=api_key)
except Exception as e:
    st.error(f"客户端初始化失败：{e}")
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

user_input = st.chat_input("请输入你的问题，比如：帮我解释 Java 中的 AOP 是什么？")

if user_input:
    st.session_state["messages"].append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    history = []
    for msg in st.session_state["messages"][:-1]:
        history.append({
            "role": msg["role"],
            "content": msg["content"]
        })

    with st.chat_message("assistant"):
        with st.spinner("AI 正在思考中..."):
            try:
                result = st.write_stream(
                    get_answer(
                        client=client,
                        question=user_input,
                        history=history,
                        model_name=model_name,
                        system_prompt=st.session_state["system_prompt"],
                        temperature=temperature
                    )
                )
            except Exception as e:
                result = format_api_error(api_vendor, e)
                st.error(result)

    st.session_state["messages"].append({"role": "assistant", "content": result})
    st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

st.markdown(
    '<div class="footer-note">Made with Streamlit · 高级美化聊天网站示例</div>',
    unsafe_allow_html=True
)
