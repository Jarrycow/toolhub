from django.shortcuts import get_object_or_404, redirect, render

from .forms import TodoForm
from .models import Todo


def index(request):
    """待办清单主页：列表 + 添加表单 + 统计。"""
    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('todo:index')
    else:
        form = TodoForm()

    todos = Todo.objects.all()
    stats = {
        'total': todos.count(),
        'done': todos.filter(done=True).count(),
        'undone': todos.filter(done=False).count(),
    }
    return render(request, 'todo/index.html', {
        'form': form,
        'todos': todos,
        'stats': stats,
    })


def toggle(request, pk):
    """切换待办的完成状态（仅接受 POST）。"""
    if request.method == 'POST':
        todo = get_object_or_404(Todo, pk=pk)
        todo.done = not todo.done
        todo.save()
    return redirect('todo:index')


def delete(request, pk):
    """删除一条待办（仅接受 POST）。"""
    if request.method == 'POST':
        get_object_or_404(Todo, pk=pk).delete()
    return redirect('todo:index')
