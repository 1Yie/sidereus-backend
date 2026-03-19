import hashlib


def get_file_md5(content: bytes) -> str:
    """计算文件内容的 MD5"""
    return hashlib.md5(content).hexdigest()


def generate_cache_key(file_hash: str, jd_text: str) -> str:
    """
    使用 hashlib 替代内置 hash()，确保重启后 Key 依然一致
    """
    # 对 JD 进行清洗，去除首尾空格和不可见字符
    clean_jd = jd_text.strip()

    # 计算 JD 的唯一哈希
    jd_hash = hashlib.md5(clean_jd.encode('utf-8')).hexdigest()

    # 组合成最终 Key
    return f"resume:v1:{file_hash}:{jd_hash}"