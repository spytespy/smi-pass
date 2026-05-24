from django import forms
from .models import LevelUpRequest, QuestCompletionRequest

# Форма для заявки на повышение уровня
class LevelUpRequestForm(forms.ModelForm):
    class Meta:
        model = LevelUpRequest
        fields = ['requested_level', 'proof']
        widgets = {
            'requested_level': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 2,
                'placeholder': 'Введите уровень (например, 2)'
            }),
            'proof': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Вставьте ссылку на скриншот или видео...'
            }),
        }
        labels = {
            'requested_level': 'Желаемый уровень',
            'proof': 'Доказательство (ссылка)',
        }

# Форма для заявки на выполнение задания
class QuestCompletionRequestForm(forms.ModelForm):
    class Meta:
        model = QuestCompletionRequest
        fields = ['quest', 'proof']
        widgets = {
            'quest': forms.Select(attrs={
                'class': 'form-control'
            }),
            'proof': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Вставьте ссылку на скриншот или видео...'
            }),
        }
        labels = {
            'quest': 'Какое задание вы выполнили?',
            'proof': 'Доказательство (ссылка)',
        }