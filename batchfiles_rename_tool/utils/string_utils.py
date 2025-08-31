import random
import string

def generate_random_string(length=10):
    # 使用字母和数字的组合
    characters = string.ascii_letters + string.digits
    # 随机选择指定长度的字符
    return ''.join(random.choice(characters) for _ in range(length))