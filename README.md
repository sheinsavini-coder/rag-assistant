# AI 简历点评工具

粘贴简历文本，AI 自动打分并给出亮点、不足、改进建议。
技术栈：Streamlit + DeepSeek

## 本地运行
1. `pip install -r requirements.txt`
2. 配置 `.streamlit/secrets.toml`：
   ```toml
   DEEPSEEK_KEY = "你的DeepSeekkey"
   ```
3. `streamlit run app.py`

## 部署
同项目1：推到 GitHub 后 Streamlit Cloud 部署，Secrets 填 DEEPSEEK_KEY