# Jarrycow 工具集

[toc]

> 主页：`http://127.0.0.1:8000`

Django 插件式个人工具集：**每个 app 一个子工具**，主网页自动收集所有子工具入口。新增一个工具只需建 app + 注册一行，主页与导航栏自动出现，零改动 `main`。

## 项目架构

```
Jarrycow/                          项目根
│
├── Jarrycow/                      Django 配置包
│   ├── settings.py                中文/上海时区/静态目录/工具自动收集配置
│   └── urls.py                    路由总表：一行一个子工具
│
├── main/          【主网页 app】  承载默认路由 /，不属于子工具
│   ├── apps.py                   无 tool_info（main 自身不进卡片列表）
│   ├── views.py                  get_tools() 遍历所有 app 收集 tool_info
│   ├── context_processors.py     把工具列表注入所有模板（导航栏用）
│   └── templates/main/index.html Banner + 工具卡片网格
│
├── todo/          【子工具】✅ 待办清单 (/todo/)
│   └── models/forms/views/urls + admin，模型+表单+CRUD 全链路
│
├── exercises/     【子工具】💪 健身动作图鉴 (/exercises/)
│   ├── data.py                   只读数据层：lru_cache 进程内缓存全量 JSON
│   ├── labels.py                 英文枚举 → 中文标签映射（部位/器械）
│   └── templates/exercises/      列表页 + 详情页
│
├── templates/base.html           全局骨架：导航栏 + 深浅模式 + 页脚
├── static/                       全局样式与脚本（Matery 风格 CSS 变量体系）
│
├── configs/                      配置中心（app.toml，唯一数据源，入 git）
│
├── dataset/                      （不入库）外部数据集
│   └── exercises-dataset         1324 个健身动作，163MB，含 data/images/videos
│
├── utils/                        通用工具库（代码居民入 git）
│   ├── config/                   配置读取层（tomllib，fail-fast）
│   └── ffmpeg                    （不入库）9.0.2 full，664MB，restore.py 重建
│
├── restore.py                    ★ 资源恢复脚本（清单读 configs/app.toml）
├── requirements.txt              依赖清单
├── manage.py
└── db.sqlite3                    （不入库）待办数据
```

## 子工具清单

| 工具 | app | 路由 | 图标 | 主色 | 数据 |
|---|---|---|---|---|---|
| 待办清单 | `todo` | `/todo/` | ✅ | `#0f9d58` | SQLite 模型 |
| 健身动作图鉴 | `exercises` | `/exercises/` | 💪 | `#ef6c00` | 只读 JSON 数据集 |

## 快速开始

```powershell
# 0) 环境要求：Python ≥3.11（tomllib）+ git（默认已装）

# 1) 装依赖
python -m pip install -r requirements.txt

# 2) 恢复不入库资源（utils/ffmpeg + dataset/，共约 830MB，清单见 configs/app.toml）
python restore.py

# 3) 初始化数据库并启动
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

## 本地资源恢复

`utils/ffmpeg`（664MB）与 `dataset/`（163MB）在 `.gitignore` 里，**git 仓库只有代码（<1MB）**。换机或新机器 clone 后，重资源通过 `restore.py` 按官方来源自动重建，而不是塞进 GitHub：

```
git 仓库（<1MB）                     本地资源（~830MB，可重建）
├─ 全部代码/模板/样式               ├─ utils/ffmpeg      ← restore.py 从
├─ configs/app.toml（清单）         ├─ dataset/exercises   GyanD/codexffmpeg 与
└─ restore.py（执行器）            │                      hasaneyldrm 仓库下载
                                    └─ 需要时重建，不备份
```

资源清单的唯一数据源是 `configs/app.toml` 的 `[resources.*]` 段，restore.py 只保留执行逻辑（下载/归整/自检），新增或调整资源改 TOML 不改代码。用法：

```powershell
python restore.py --list      # 查看资源清单与安装状态
python restore.py --check     # 只探测下载源连通性（直连→自动切代理）
python restore.py             # 安装缺失资源，已装的自动跳过
python restore.py --force     # 删除重装（交互确认，--yes 跳过）
python restore.py ffmpeg      # 只处理指定 key
```

## 配置中心（configs/app.toml）

项目统一配置中心，TOML 格式，Python ≥3.11 内置 `tomllib` 读取，零第三方依赖。三条规矩：

1. **分段认领**：顶层键=域名（`[resources]` / `[todo]` / `[exercises]`…），各消费者只读自己的段
2. **运行时只读**：修改 = 人工编辑 + git commit；任何代码不回写配置
3. **fail-fast**：文件缺失/语法错/缺段立即终止并报路径行号，不静默回退默认值

读取层在 `utils/config/loader.py`，两个消费者各自在文件顶部加载，不建共享调用方。`settings.py` 只做翻译——把 TOML 挂成 Django settings 变量（如 `EXERCISES_DATASET_DIR` 由 `[resources.exercises].target` 派生），app 不感知 TOML 的存在。

> “人决定的、低频变的、改了值得进 git 的”才进配置中心；程序运行中记录的属状态，归数据库/浏览器存储。

## 项目本地资源清单（不入库，需手工恢复）

| 目录 | 来源 | 版本 | 大小 | 恢复方式 |
|---|---|---|---|---|
| utils/ffmpeg | gyan.dev FFmpeg full build（[GyanD/codexffmpeg](https://github.com/GyanD/codexffmpeg)） | 9.0.2 | 664MB | 官网下载解压，或运行 `python restore.py` |
| dataset/exercises-dataset | [hasaneyldrm/exercises-dataset](https://github.com/hasaneyldrm/exercises-dataset) | 1324 条 | 163MB | git clone / 下载 zip 到 `dataset/`，或运行脚本 |
| db.sqlite3 | 本地生成 | - | 132KB | `python manage.py migrate` 即可重建结构 |

> db.sqlite3 中已有的待办数据属临时数据，不在备份/恢复范围。

## 新增子工具（4 步）

1. `python manage.py startapp <名字>`
2. `<app>/apps.py`：AppConfig 定义 `tool_info`（url 与挂载前缀一致）；手动创建 `<app>/templates/<app>/` 目录和 `urls.py`
3. `settings.py` INSTALLED_APPS 注册一行
4. 项目 `urls.py` 加 `path('<前缀>/', include('<app>.urls'))`

主页卡片与导航栏自动出现。约定：状态修改（勾选/删除）只接受 POST 并带 `{% csrf_token %}`；涉及数据的新工具走模型+迁移；只读数据源型工具参考 `exercises/` 的 data.py 模式。

## 媒体版权

- **健身动作图鉴**：数据与媒体来自 GitHub 项目 [hasaneyldrm/exercises-dataset](https://github.com/hasaneyldrm/exercises-dataset)（数据部分 MIT，见其 LICENSE/NOTICE）。动作演示图与 GIF 版权归 **© Gym visual — https://gymvisual.com/**，随数据集以授权方式再分发，仅限 180×180 原始分辨率展示（页面已内嵌署名）。
- **FFmpeg**：GPL/LGPL；二进制为 gyan.dev 官方构建，GitHub 镜像 [GyanD/codexffmpeg](https://github.com/GyanD/codexffmpeg)，上游源码 [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg)。

> AI生成
