from django import forms
from .models import Comment

class CommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 rounded-xl border border-gray-200 focus:outline-none focus:ring-2 focus:ring-teal-400 focus:border-transparent resize-none',
                'rows': 4,
                'placeholder': 'Напишіть свій коментар....' 
            })
        }
        labels = {
            'content': 'Ваш коментар'
        }

    def clean_content(self):
        content = self.cleaned_data.get('content')
        if not content or content.strip() == '':
            raise forms.ValidationError('Коментар не може бути порожнім')
        if len(content) < 3:
            raise forms.ValidationError('Коментар занадто короткий (мінімум 3 символи)')
        if len(content) > 500:
            raise forms.ValidationError('Коментар занадто довгий (максимум 500 символів)')
        return content