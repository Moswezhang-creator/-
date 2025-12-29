import streamlit as st
from openai import OpenAI

# -----------------------------------------------------------------------------
# 1. 页面配置 (网页标题和图标)
# -----------------------------------------------------------------------------
st.set_page_config(page_title="景观生图提示词助手", page_icon="🌳", layout="centered")

# 标题
st.title("🌳 景观设计 AI 提示词生成器")
st.caption("Powered by DeepSeek | 专为风景园林生图打造")

# -----------------------------------------------------------------------------
# 2. 侧边栏配置 (输入API Key)
# -----------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ 设置")
    # 建议：实际部署时不要把Key写死在代码里，而是通过输入框或环境变量获取
    api_key = st.text_input("请输入 DeepSeek API Key", type="password")
    st.markdown("[点击获取 DeepSeek API Key](https://platform.deepseek.com/)")
    
    # 风格选择 (作为附加信息喂给AI)
    render_style = st.selectbox(
        "选择渲染风格",
        ["写实照片级 (Photorealistic)", "极简线稿 (Line Drawing)", "水彩风格 (Watercolor)", "赛博朋克 (Cyberpunk)", "轴测分析图 (Isometric)"]
    )

# -----------------------------------------------------------------------------
# 3. 核心功能区
# -----------------------------------------------------------------------------

# 用户输入需求
user_input = st.text_area("在此描述你的场景需求 (例如：一个现代风格的滨水公园，有木栈道和芦苇，黄昏光照...)", height=150)

# 按钮
if st.button("✨ 生成提示词 (Prompt)", type="primary"):
    if not api_key:
        st.error("请先在左侧侧边栏输入 API Key！")
    elif not user_input:
        st.warning("请输入场景描述！")
    else:
        # 初始化 DeepSeek 客户端
        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

        # ----------------------------------------------------------
        # 核心逻辑：定义系统指令 (System Prompt)
        # 告诉 DeepSeek 它是一个生图专家，不仅要翻译，还要润色
        # ----------------------------------------------------------
        system_prompt = f"""
        你是一位精通 Midjourney 和 Stable Diffusion 的提示词专家，同时也非常懂风景园林设计。
        用户的需求是：{user_input}
        用户选择的风格是：{render_style}

        请执行以下任务：
        1. 理解用户的设计意图，补充必要的细节（如：光照、构图、材质、天气、渲染引擎关键词）。
        2. 生成一段中文提示词（便于用户检查理解）。
        3. 生成一段高质量的英文提示词（用于直接复制去生图）。
        
        请严格按照以下格式输出：
        【中文优化版】：
        (内容...)
        
        【英文 Prompt】：
        (内容...)
        """

        try:
            with st.spinner("DeepSeek 正在思考构图和光影..."):
                response = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system", "content": "你是一个专业的AI绘画提示词生成助手。"},
                        {"role": "user", "content": system_prompt},
                    ],
                    stream=False
                )
                
                result = response.choices[0].message.content
                
                # ----------------------------------------------------------
                # 4. 展示结果
                # ----------------------------------------------------------
                st.success("生成成功！")
                st.markdown(result)
                
                # 这里的代码是为了解析出英文部分方便复制 (简单的字符串处理)
                if "【英文 Prompt】" in result:
                    eng_prompt = result.split("【英文 Prompt】：")[-1].strip()
                    st.code(eng_prompt, language="bash") # 显示为代码块，右上角有一键复制按钮

        except Exception as e:
            st.error(f"发生错误: {e}")

# -----------------------------------------------------------------------------
# 底部说明
# -----------------------------------------------------------------------------
st.divider()

st.markdown("💡 **使用技巧**：描述越具体（包含主体、环境、氛围），生成的提示词越精准。")
