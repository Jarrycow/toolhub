#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Jarrycow 工具集 —— 本地资源一键恢复脚本。

资源清单的唯一数据源是 configs/app.toml 的 [resources.*] 段
（经 utils/config/loader.py 读取）；本文件只保留执行逻辑：
网络下载（直连→代理）、解压归整、装后自检。新增/调整资源改 TOML，不改本文件。

用法（默认 Python 即可，仅标准库）：
  python restore.py            # 安装缺失资源（已有则跳过），装完自动验证
  python restore.py --list     # 只看清单，不下载
  python restore.py --check    # 只探测下载源连通性
  python restore.py --force    # 删除现有目标目录并重装（--yes 跳过确认）
  python restore.py ffmpeg     # 只处理指定 key

网络策略：直连优先，失败自动走本地代理（默认 http://127.0.0.1:7890，
环境变量 JC_PROXY 可覆盖或置空禁用）。

db.sqlite3 不属可下载资源：新机器执行 `python manage.py migrate` 重建。
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

# 项目根 = 本文件所在目录；utils/config 从这里导入
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from utils.config import load_section  # noqa: E402

# ---------------------------------------------------------------------------
# 从配置中心取得资源表（TOML dict 形态；路径一律相对项目根解析）
# ---------------------------------------------------------------------------

_RESOURCES = load_section('resources')
RESOURCES = [
    {**cfg, 'key': key, 'target': ROOT / cfg['target'],
     'marker': Path(cfg['marker']), 'title': cfg.get('title', key)}
    for key, cfg in _RESOURCES.items()
]

PROXY_DEFAULT = 'http://127.0.0.1:7890'
BLOCK = 1024 * 1024  # 1MB 进度粒度
CONNECT_TIMEOUT = 15


# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------

def log(msg):
    print(msg, flush=True)


def meg(num):
    return f'{num / 1048576:.1f}MB'


def proxy_url():
    """代理地址：环境变量 JC_PROXY 优先；设为空串则禁用。"""
    env = os.environ.get('JC_PROXY')
    if env is not None:
        return env.strip()
    return PROXY_DEFAULT


def open_url(url, use_proxy, method='GET', sink=None):
    """下载/探测一个 URL。use_proxy=None 表示直连；sink 给定时写入并返回字节数。"""
    handlers = []
    if use_proxy:
        handlers.append(urllib.request.ProxyHandler({
            'http': use_proxy, 'https': use_proxy}))
    opener = urllib.request.build_opener(*handlers)
    opener.addheaders = [('User-Agent', 'Mozilla/5.0 (restore.py)')]
    with opener.open(urllib.request.Request(url, method=method),
                     timeout=CONNECT_TIMEOUT) as resp:
        if sink is None:
            return resp
        total = 0
        while True:
            chunk = resp.read(BLOCK)
            if not chunk:
                break
            sink.write(chunk)
            total += len(chunk)
        return total


def fetch(url, download_to=None, head_only=False):
    """带「直连→代理」回退的取 URL；返回 (字节数, 经由代理?)。"""
    attempts = [('直连', None)]
    if proxy_url():
        attempts.append(('代理 ' + proxy_url(), proxy_url()))
    last_err = None
    for label, proxy in attempts:
        try:
            if head_only:
                open_url(url, proxy, method='HEAD')
                return 0, label
            with open(download_to, 'wb') as fh:
                size = open_url(url, proxy, method='GET', sink=fh)
            return size, label
        except (urllib.error.URLError, OSError, TimeoutError) as err:
            last_err = err
            log(f'    [{label} 失败] {err}')
    raise RuntimeError(f'直连与代理均失败：{url}') from last_err


def installed(res):
    """是否已按当前结构安装（以标志文件为准）。"""
    return (res['target'] / res['marker']).is_file()


# ---------------------------------------------------------------------------
# 装后自检（逻辑属代码，配置只存数据；新资源加一个校验函数即可）
# ---------------------------------------------------------------------------

def _verify_ffmpeg(res):
    try:
        out = subprocess.run(
            [str(res['target'] / 'bin' / 'ffmpeg.exe'), '-version'],
            capture_output=True, text=True, timeout=30)
        first = (out.stdout or out.stderr).splitlines()[0]
        return None if first.startswith('ffmpeg version') else f'异常输出: {first}'
    except Exception as err:  # noqa: BLE001
        return f'运行 ffmpeg.exe 失败: {err}'


def _verify_exercises(res):
    try:
        with open(res['target'] / 'data' / 'exercises.json', encoding='utf-8') as fh:
            data = json.load(fh)
        return None if len(data) == 1324 else f'条目数 {len(data)} != 1324'
    except Exception as err:  # noqa: BLE001
        return f'解析 exercises.json 失败: {err}'


VERIFIERS = {
    'ffmpeg': _verify_ffmpeg,
    'exercises': _verify_exercises,
}


def verify(res):
    """安装后自检：通过返回 None，失败返回原因字符串。"""
    fn = VERIFIERS.get(res['key'])
    return fn(res) if fn else None


# ---------------------------------------------------------------------------
# 安装主流程
# ---------------------------------------------------------------------------

def install(res, force=False, assume_yes=False):
    target = res['target']

    if installed(res):
        why = verify(res)
        if why:
            log(f"  ⚠ 已存在但校验失败（{why}），建议 --force 重装")
        else:
            log(f"  ✅ 已安装（{res['version']}），跳过")
        return True

    if force and target.exists():
        if not assume_yes:
            ans = input(f'  将删除 {target} 并重装，确认？[y/N] ').strip().lower()
            if ans != 'y':
                log('  已取消')
                return False
        shutil.rmtree(target)

    log(f"  ↓ 下载 {res['url']}")
    tmp_dir = Path(tempfile.mkdtemp(prefix=f"restore-{res['key']}-"))
    zip_path = tmp_dir / 'dl.zip'
    try:
        size, via = fetch(res['url'], download_to=str(zip_path))
        log(f'    完成 {meg(size)}（经{via}）')

        log(f'  ⤴ 解压并归位到 {target}')
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(tmp_dir / 'x')
        inner = tmp_dir / 'x' / res['strip_root']
        if not inner.is_dir():  # 宽容处理：包内目录名与预期不符
            roots = [p for p in (tmp_dir / 'x').iterdir() if p.is_dir()]
            if len(roots) != 1:
                raise RuntimeError(f'zip 结构与预期不符：期望 1 个根目录 {res["strip_root"]!r}')
            inner = roots[0]
        shutil.move(str(inner), str(target))

        for junk in res['remove_after']:
            j = target / junk
            if j.is_dir():
                shutil.rmtree(j, ignore_errors=True)
            elif j.is_file():
                j.unlink(missing_ok=True)

        why = verify(res)
        if why:
            raise RuntimeError(f'安装后校验失败: {why}')
        log(f"  ✅ 安装完成（{res['version']}）")
        return True
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------

def show_list():
    log(f'资源清单（configs/app.toml → [resources]）')
    log(f"  {'key':<10}{'目标目录':<28}{'版本':<26}{'状态'}")
    for res in RESOURCES:
        state = '✅ 已安装' if installed(res) else '—  未安装'
        rel = str(res['target'].relative_to(ROOT))
        log(f"  {res['key']:<10}{rel:<28}{res['version']:<26}{state}")


def check_sources():
    ok = True
    for res in RESOURCES:
        log(f"  探测 {res['key']}: {res['url']}")
        try:
            _, via = fetch(res['url'], head_only=True)
            log(f'    可达（经{via}）')
        except Exception as err:  # noqa: BLE001
            ok = False
            log(f'    ✗ 不可达：{err}')
    return ok


def main():
    args = sys.argv[1:]
    if '--list' in args:
        show_list()
        return 0
    if '--check' in args:
        return 0 if check_sources() else 1
    force = '--force' in args
    yes = '--yes' in args
    keys = [a for a in args if not a.startswith('--')]
    unknown = [k for k in keys if k not in {r['key'] for r in RESOURCES}]
    if unknown:
        log(f'未知资源 key：{unknown}（可用 --list 查看）')
        return 2

    log('Jarrycow 本地资源恢复开始')
    fails = []
    for res in RESOURCES:
        if keys and res['key'] not in keys:
            continue
        log(f"— {res['title']}（{res['repo']}）")
        try:
            if not install(res, force=force, assume_yes=yes):
                fails.append(res['key'])
        except Exception as err:  # noqa: BLE001
            fails.append(res['key'])
            log(f'  ✗ 失败：{err}')
    if fails:
        log(f'汇总：{len(RESOURCES) - len(fails)}/{len(RESOURCES)} 完成；失败：{fails}')
        return 1
    log('全部就绪。数据库结构恢复请另执行：python manage.py migrate')
    return 0


if __name__ == '__main__':
    sys.exit(main())
