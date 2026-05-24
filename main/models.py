from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Модель прогресса пользователя (уровень и XP)
class UserProgress(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    current_level = models.IntegerField(default=1)
    total_xp = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.username} - Уровень {self.current_level}"

# Награда за уровень
class LevelReward(models.Model):
    level = models.IntegerField(unique=True)
    reward_text = models.CharField(max_length=200)
    reward_code = models.CharField(max_length=100, blank=True, help_text="Код для активации награды")

    def __str__(self):
        return f"Уровень {self.level}: {self.reward_text}"

# Тип задания (ежедневное / еженедельное)
class Quest(models.Model):
    DAILY = 'daily'
    WEEKLY = 'weekly'
    TYPE_CHOICES = [
        (DAILY, 'Ежедневное'),
        (WEEKLY, 'Еженедельное'),
    ]

    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    title = models.CharField(max_length=100)
    description = models.TextField()
    xp_reward = models.IntegerField(default=10)

    def __str__(self):
        return f"{self.get_type_display()}: {self.title}"

# Факт выполнения задания (создаётся ТОЛЬКО после одобрения админом)
class CompletedQuest(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quest = models.ForeignKey(Quest, on_delete=models.CASCADE)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'quest', 'completed_at']

    def __str__(self):
        return f"{self.user.username} - {self.quest.title}"

# ЗАЯВКА НА ПОВЫШЕНИЕ УРОВНЯ
class LevelUpRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'На рассмотрении'),
        ('approved', 'Одобрено'),
        ('rejected', 'Отклонено'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    requested_level = models.IntegerField()
    proof = models.TextField(help_text="Ссылка на скриншот или видео доказательство")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    comment = models.TextField(blank=True, help_text="Комментарий админа при отклонении")

    def __str__(self):
        return f"{self.user.username}: {self.requested_level} уровень - {self.status}"

# ЗАЯВКА НА ПОДТВЕРЖДЕНИЕ ЗАДАНИЯ
class QuestCompletionRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'На рассмотрении'),
        ('approved', 'Одобрено'),
        ('rejected', 'Отклонено'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    quest = models.ForeignKey(Quest, on_delete=models.CASCADE)
    proof = models.TextField(help_text="Ссылка на скриншот или видео доказательство")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    comment = models.TextField(blank=True, help_text="Комментарий админа при отклонении")

    class Meta:
        unique_together = ['user', 'quest', 'created_at']

    def __str__(self):
        return f"{self.user.username}: {self.quest.title} - {self.status}"

# РОЛИ ПОЛЬЗОВАТЕЛЕЙ
class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=20, default='green', help_text="Цвет роли: green, lightpink, pink, red, gray")
    order = models.IntegerField(default=0, help_text="Порядок сортировки (чем меньше, тем выше)")
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['order', 'name']

# СВЯЗЬ ПОЛЬЗОВАТЕЛЯ С РОЛЬЮ
class UserRoleAssignment(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='role_assignment')
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True)
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_roles')
    
    def __str__(self):
        role_name = self.role.name if self.role else 'Нет роли'
        return f"{self.user.username} - {role_name}"