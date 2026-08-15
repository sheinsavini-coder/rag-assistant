# ========== 项目2：AI 简历点评工具（Streamlit）==========
# 功能：粘贴简历 -> AI 打分、找亮点、挑不足、给建议
# 运行：streamlit run app.py
# 部署：同项目1，Streamlit Cloud + secrets 填 DEEPSEEK_KEY

import streamlit as st
import requests, json, sys, re, io

st.set_page_config(page_title="简历点评助手", page_icon="")

# ---------- 调用 DeepSeek ----------
def deepseek_chat(messages):
    resp = requests.post(
        "https://api.deepseek.com/chat/completions",
        headers={"Authorization": f"Bearer {st.secrets['DEEPSEEK_KEY']}"},
        json={"model": "deepseek-chat", "messages": messages}, timeout=30)
    return resp.json()["choices"][0]["message"]["content"]

def extract_json(text):
    # 防弹解析：AI 可能输出 ```json 代码块或前后带说明文字
    text = re.sub(r"```(?:json)?", "", text).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        text = text[start:end+1]
    return json.loads(text)

def extract_text_from_file(uploaded):
    # 支持 txt / docx / pdf 三种简历格式
    name = uploaded.name.lower()
    data = uploaded.getvalue()
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")
    if name.endswith(".docx"):
        import docx
        from docx.oxml.ns import qn
        doc = docx.Document(io.BytesIO(data))
        # 遍历底层 XML，捕获段落/表格/文本框里的所有文字
        texts = []
        for node in doc.element.body.iter():
            if node.tag == qn("w:t"):
                texts.append(node.text or "")
        return "".join(texts)
    if name.endswith(".pdf"):
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    return ""

# ---------- 界面 ----------
st.title("简历点评助手")
st.caption("粘贴你的简历，获取专业的亮点、不足与改进建议")

resume_text = st.text_area("粘贴简历内容", height=300)   # 空1：多行文本框组件（text_area）
uploaded = st.file_uploader("或上传简历文件（支持 txt / docx / pdf）", type=["txt", "docx", "pdf"])
if uploaded:
    resume_text = extract_text_from_file(uploaded)
    if not resume_text.strip():
        st.warning("未能从文件中提取到文字（.doc 旧格式请先另存为 docx 或 pdf）")
    else:
        st.info(f"已读取文件：{uploaded.name}（{len(resume_text)} 字）")

if st.button("开始点评"):
    if not resume_text.strip():
        st.warning("请先粘贴或上传简历")
    else:
        prompt = f"""你是资深HR和职业规划师。
任务：点评下面这份简历，输出中文。
输出要求：只输出 JSON，格式如下：
{{"总分": 85, "亮点": ["..."], "不足": ["..."], "改进建议": ["..."]}}

简历：
{resume_text}"""
        with st.spinner("AI 正在点评..."):
            reply = deepseek_chat([{"role": "user", "content": prompt}])
        try:
            result = extract_json(reply)   # 解析 AI 返回的 JSON（支持代码块/多余文字）
            st.metric("总分", result.get("总分", "-"))   # 键不存在也不报错
            st.subheader("亮点")
            for x in result.get("亮点", []):
                st.write("•", x)
            st.subheader("不足")
            for x in result.get("不足", []):
                st.write("•", x)
            st.subheader("改进建议")
            for x in result.get("改进建议", result.get("建议", [])):
                st.write("•", x)
        except Exception:
            st.error("AI 返回格式异常，请再试一次")

# ---------- 本地测试 ----------
# 1. 配置 .streamlit/secrets.toml（和项目1一样，DEEPSEEK_KEY）
# 2. streamlit run app.py
# 3. 把 resume/简历V1.md 的内容粘贴进去 -> 开始点评
# 4. 看看 AI 给的建议，和我们改简历的方向对不对得上
