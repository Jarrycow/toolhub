"""配置读取包：configs/app.toml 的唯一加载层。

使用方式：
    from utils.config import load, load_section
"""
from .loader import CONFIG_PATH, load, load_section

__all__ = ['load', 'load_section', 'CONFIG_PATH']
