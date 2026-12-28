from django.apps import AppConfig


class MainConfig(AppConfig):
    """主网页（工具集合入口）。

    注意：main 自身不是子工具，故不定义 `tool_info`；
    主页通过 tool_info 自动收集所有子工具。
    """

    name = 'main'
    verbose_name = '主页'
