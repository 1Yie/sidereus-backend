import json
from openai import OpenAI
from app.core.config import settings

def get_ai_client():
    """
    延迟获取 AI 客户端，确保此时 settings 已加载环境变量
    """
    if not settings.DASHSCOPE_API_KEY:
        # 这里抛出异常或打印警告，方便调试
        raise ValueError("CRITICAL: DASHSCOPE_API_KEY is not set in environment or .env file")

    return OpenAI(
        api_key=settings.DASHSCOPE_API_KEY,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
    )


async def get_ai_evaluation(resume_text: str, job_description: str = ""):
    """
    核心业务逻辑：利用 AI 提取信息并评分
    """

    # 在函数内部获取 client，确保环境变量已就绪
    try:
        client = get_ai_client()
    except Exception as e:
        return {
            "error": "配置加载失败",
            "detail": str(e),
            "status": "error"
        }

    # 构建系统级指令
    system_prompt = """
    你是一位资深的 HR 专家和简历分析助手。你的任务是解析简历文本并提取关键信息。

    【输出约束】：
    1. 必须严格按照 JSON 格式输出，不要包含任何解释性文字。
    2. 如果某项信息缺失，请填入 null 或空字符串。
    3. 评分范围为 0-100，基于技能匹配度、工作经验和学历背景。
    """

    # 构建用户级指令
    user_prompt = f"""
    请分析以下简历内容，并结合岗位需求（如果有）进行评估。

    --- 简历内容 ---
    {resume_text}

    --- 岗位需求 ---
    {job_description if job_description else "通用互联网开发/技术岗位"}

    --- 返回格式要求 (JSON) ---
    {{
        "basic_info": {{
            "name": "姓名",
            "phone": "电话",
            "email": "邮箱",
            "address": "地址/城市"
        }},
        "career_summary": {{
            "work_years": "工作年限(数字)",
            "education": "最高学历",
            "expect_salary": "期望薪资(若有)"
        }},
        "skills": ["技能标签1", "技能标签2"],
        "project_experience": [
            {{ "name": "项目名称", "role": "职责", "summary": "简述" }}
        ],
        "match_score": 85,
        "analysis_report": {{
            "advantages": ["优势1", "优势2"],
            "disadvantages": ["不足点1"],
            "suggestion": "面试建议或改进建议"
        }}
    }}
    """

    try:
        # 调用 AI 模型
        response = client.chat.completions.create(
            model="qwen-plus",  # 阿里云通义千问模型
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            # 强制要求 AI 返回 JSON 对象
            response_format={"type": "json_object"}
        )

        # 解析并返回结果
        raw_result = response.choices[0].message.content
        return json.loads(raw_result)

    except Exception as e:
        # 异常处理：捕获 API 调用错误（如 Key 错误、欠费、频率限制等）
        return {
            "error": "AI 分析请求失败",
            "detail": str(e),
            "status": "partial_success"
        }