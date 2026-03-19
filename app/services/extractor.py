import pdfplumber
from io import BytesIO


async def parse_pdf_from_bytes(content: bytes) -> str:
    """
    直接从内存字节流解析 PDF (适配 FastAPI 的 file.read())
    """
    text_content = []
    try:
        # 使用 BytesIO 将字节流包装成文件类对象
        with pdfplumber.open(BytesIO(content)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)

        # 合并文本并去除多余空白字符
        full_text = "\n".join(text_content)
        return " ".join(full_text.split())

    except Exception as e:
        # 抛出异常供 main.py 的 try-except 捕获
        raise ValueError(f"PDF 解析失败: {str(e)}")