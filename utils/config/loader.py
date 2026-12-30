# -*- coding: utf-8 -*-
"""configs/app.toml 读取层 —— 唯一数据源，只读，fail-fast。

规矩（与 README「配置中心」节一致）：
- 本模块不做任何写入；配置变更 = 人工编辑 + git commit
- 文件缺失/语法错/缺段 → 立即退出并给出路径与行号，不静默回退默认值
- 各消费者只读自己认领的段（restore.py 读 resources，settings 读全份做翻译）
"""
import sys
import tomllib
from pathlib import Path

# utils/config/loader.py → utils/config/ → utils/ → 项目根
BASE_DIR = Path(__file__).resolve().parent.parent.parent
CONFIG_PATH = BASE_DIR / 'configs' / 'app.toml'


def load():
    """整份配置（dict）。"""
    try:
        with open(CONFIG_PATH, 'rb') as fh:
            return tomllib.load(fh)
    except FileNotFoundError:
        sys.exit(f'[配置缺失] {CONFIG_PATH} 不存在；配置随 git 分发，请完整 clone 仓库')
    except tomllib.TOMLDecodeError as exc:
        sys.exit(f'[配置损坏] {CONFIG_PATH} 语法错误：{exc}')


def load_section(name):
    """读取指定段（如 load_section('resources')）。段不是表则报错。"""
    data = load()
    if name not in data:
        sys.exit(f'[段缺失] {CONFIG_PATH} 中不存在 [{name}] 段')
    section = data[name]
    if not isinstance(section, dict):
        sys.exit(f'[段异常] [{name}] 不是表（table），无法按段读取')
    return section
