from django.contrib import admin
from .models import (
    UserProgress,
    LevelReward,
    Quest,
    CompletedQuest,
    LevelUpRequest,
    QuestCompletionRequest,
    Role,
    UserRoleAssignment
)

# Стандартная регистрация
admin.site.register(UserProgress)
admin.site.register(LevelReward)
admin.site.register(Quest)
admin.site.register(CompletedQuest)

# Админка для заявок на повышение уровня
class LevelUpRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'requested_level', 'status', 'created_at']
    list_filter = ['status']
    actions = ['approve_requests', 'reject_requests']

    def approve_requests(self, request, queryset):
        for req in queryset:
            if req.status == 'pending':
                progress, _ = UserProgress.objects.get_or_create(user=req.user)
                if req.requested_level > progress.current_level:
                    progress.current_level = req.requested_level
                    progress.save()
                req.status = 'approved'
                req.save()
        self.message_user(request, f"✅ Одобрено {queryset.count()} заявок на повышение уровня")
    approve_requests.short_description = "✅ Одобрить выбранные заявки на уровень"

    def reject_requests(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f"❌ Отклонено {queryset.count()} заявок на повышение уровня")
    reject_requests.short_description = "❌ Отклонить выбранные заявки на уровень"

admin.site.register(LevelUpRequest, LevelUpRequestAdmin)

# Админка для заявок на выполнение заданий
class QuestCompletionRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'quest', 'status', 'created_at']
    list_filter = ['status']
    actions = ['approve_requests', 'reject_requests']

    def approve_requests(self, request, queryset):
        for req in queryset:
            if req.status == 'pending':
                progress, _ = UserProgress.objects.get_or_create(user=req.user)
                progress.total_xp += req.quest.xp_reward
                progress.save()
                CompletedQuest.objects.create(
                    user=req.user,
                    quest=req.quest,
                    completed_at=req.created_at
                )
                req.status = 'approved'
                req.save()
        self.message_user(request, f"✅ Одобрено {queryset.count()} заявок на задания")
    approve_requests.short_description = "✅ Одобрить выбранные заявки на задания"

    def reject_requests(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f"❌ Отклонено {queryset.count()} заявок на задания")
    reject_requests.short_description = "❌ Отклонить выбранные заявки на задания"

admin.site.register(QuestCompletionRequest, QuestCompletionRequestAdmin)

# Регистрация ролей в админке
@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'order']
    list_editable = ['color', 'order']
    list_display_links = ['name']

@admin.register(UserRoleAssignment)
class UserRoleAssignmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'assigned_at', 'assigned_by']
    list_filter = ['role']
    search_fields = ['user__username', 'role__name']