from django.db import models


class Todo(models.Model):
    """一条待办事项。"""

    title = models.CharField('内容', max_length=200)
    done = models.BooleanField('已完成', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '待办'
        verbose_name_plural = '待办'
        # 未完成的排前面，同组内新的排前面
        ordering = ['done', '-created_at']

    def __str__(self):
        return self.title
