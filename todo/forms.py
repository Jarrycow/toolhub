from django import forms

from .models import Todo


class TodoForm(forms.ModelForm):
    """添加待办：只暴露 title 字段。

    title 显式声明为 required=False（不渲染 HTML required 属性），
    空内容校验统一由 clean_title 给出中文提示，避免浏览器原生气泡
    与站点英文/风格不一致。
    """

    title = forms.CharField(
        required=False,
        max_length=200,
        widget=forms.TextInput(attrs={
            'placeholder': '写下要做的事，回车即可添加…',
            'autocomplete': 'off',
            'autofocus': 'autofocus',
        }),
    )

    class Meta:
        model = Todo
        fields = ['title']

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('内容不能为空')
        return title
