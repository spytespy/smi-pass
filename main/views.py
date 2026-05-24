from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Q
from .models import UserProgress, LevelReward, Quest, CompletedQuest, LevelUpRequest, QuestCompletionRequest, Role, UserRoleAssignment
from .forms import LevelUpRequestForm, QuestCompletionRequestForm

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProgress.objects.create(user=user)
            login(request, user)
            return redirect('/')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

@login_required
def index(request):
    progress, _ = UserProgress.objects.get_or_create(user=request.user)
    return render(request, 'index.html', {'progress': progress})

def leaderboard(request):
    users_data = UserProgress.objects.select_related('user', 'user__role_assignment', 'user__role_assignment__role').all().order_by('-current_level', '-total_xp')
    
    leaderboard_data = []
    for progress in users_data:
        role_assignment = getattr(progress.user, 'role_assignment', None)
        role = role_assignment.role if role_assignment and role_assignment.role else None
        leaderboard_data.append({
            'user': progress.user,
            'level': progress.current_level,
            'xp': progress.total_xp,
            'role': role,
        })
    
    return render(request, 'leaderboard.html', {'leaderboard': leaderboard_data})

@login_required
def profile(request):
    progress, _ = UserProgress.objects.get_or_create(user=request.user)
    rewards = LevelReward.objects.all()
    
    available_rewards = []
    for reward in rewards:
        if reward.level <= progress.current_level:
            available_rewards.append(reward)
    
    today = timezone.now().date()
    daily_quests = Quest.objects.filter(type='daily')
    daily_completed = CompletedQuest.objects.filter(
        user=request.user,
        quest__type='daily',
        completed_at__date=today
    ).values_list('quest_id', flat=True)
    
    week_start = timezone.now() - timedelta(days=timezone.now().weekday())
    weekly_quests = Quest.objects.filter(type='weekly')
    weekly_completed = CompletedQuest.objects.filter(
        user=request.user,
        quest__type='weekly',
        completed_at__date__gte=week_start
    ).values_list('quest_id', flat=True)
    
    context = {
        'progress': progress,
        'rewards': available_rewards,
        'daily_quests': daily_quests,
        'daily_completed': daily_completed,
        'weekly_quests': weekly_quests,
        'weekly_completed': weekly_completed,
    }
    return render(request, 'profile.html', context)

@login_required
def submit_level_request(request):
    progress, _ = UserProgress.objects.get_or_create(user=request.user)
    next_level = progress.current_level + 1
    
    if request.method == 'POST':
        form = LevelUpRequestForm(request.POST)
        if form.is_valid():
            level_request = form.save(commit=False)
            level_request.user = request.user
            existing = LevelUpRequest.objects.filter(
                user=request.user,
                requested_level=level_request.requested_level,
                status='pending'
            ).exists()
            if existing:
                messages.error(request, "Заявка на этот уровень уже ожидает рассмотрения")
            else:
                level_request.save()
                messages.success(request, "Заявка на повышение уровня отправлена на рассмотрение")
                return redirect('profile')
    else:
        form = LevelUpRequestForm(initial={'requested_level': next_level})
    
    return render(request, 'submit_request.html', {'form': form, 'current_level': progress.current_level})

@login_required
def submit_quest_request(request):
    if request.method == 'POST':
        form = QuestCompletionRequestForm(request.POST)
        if form.is_valid():
            quest_request = form.save(commit=False)
            quest_request.user = request.user
            existing = QuestCompletionRequest.objects.filter(
                user=request.user,
                quest=quest_request.quest,
                status='pending'
            ).exists()
            if existing:
                messages.error(request, "Заявка на это задание уже ожидает рассмотрения")
            else:
                quest_request.save()
                messages.success(request, "Заявка на выполнение задания отправлена на рассмотрение")
                return redirect('profile')
    else:
        form = QuestCompletionRequestForm()
    
    return render(request, 'submit_quest_request.html', {'form': form})

@login_required
def my_requests(request):
    level_requests = LevelUpRequest.objects.filter(user=request.user).order_by('-created_at')
    quest_requests = QuestCompletionRequest.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_requests.html', {
        'level_requests': level_requests,
        'quest_requests': quest_requests
    })

# ========== АДМИН-ПАНЕЛЬ ==========

@staff_member_required
def admin_dashboard(request):
    from django.contrib.auth.models import User
    pending_level_requests = LevelUpRequest.objects.filter(status='pending').count()
    pending_quest_requests = QuestCompletionRequest.objects.filter(status='pending').count()
    total_users = User.objects.count()
    
    return render(request, 'admin_dashboard.html', {
        'pending_level_requests': pending_level_requests,
        'pending_quest_requests': pending_quest_requests,
        'total_users': total_users,
    })

@staff_member_required
def admin_level_requests(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        request_ids = request.POST.getlist('request_ids')
        
        if action == 'approve':
            for req_id in request_ids:
                req = LevelUpRequest.objects.get(id=req_id)
                if req.status == 'pending':
                    progress, _ = UserProgress.objects.get_or_create(user=req.user)
                    if req.requested_level > progress.current_level:
                        progress.current_level = req.requested_level
                        progress.save()
                    req.status = 'approved'
                    req.save()
            messages.success(request, f"Одобрено {len(request_ids)} заявок")
        elif action == 'reject':
            for req_id in request_ids:
                req = LevelUpRequest.objects.get(id=req_id)
                req.status = 'rejected'
                req.save()
            messages.success(request, f"Отклонено {len(request_ids)} заявок")
        
        return redirect('admin_level_requests')
    
    requests = LevelUpRequest.objects.filter(status='pending').order_by('-created_at')
    return render(request, 'admin_level_requests.html', {'requests': requests})

@staff_member_required
def admin_quest_requests(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        request_ids = request.POST.getlist('request_ids')
        
        if action == 'approve':
            for req_id in request_ids:
                req = QuestCompletionRequest.objects.get(id=req_id)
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
            messages.success(request, f"Одобрено {len(request_ids)} заявок на задания")
        elif action == 'reject':
            for req_id in request_ids:
                req = QuestCompletionRequest.objects.get(id=req_id)
                req.status = 'rejected'
                req.save()
            messages.success(request, f"Отклонено {len(request_ids)} заявок на задания")
        
        return redirect('admin_quest_requests')
    
    requests = QuestCompletionRequest.objects.filter(status='pending').order_by('-created_at')
    return render(request, 'admin_quest_requests.html', {'requests': requests})

@staff_member_required
def admin_users(request):
    users_data = UserProgress.objects.select_related('user').all().order_by('-current_level', '-total_xp')
    return render(request, 'admin_users.html', {'users': users_data})

@staff_member_required
def admin_roles(request):
    from django.contrib.auth.models import User
    users = User.objects.all()
    roles = Role.objects.all()
    
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        role_id = request.POST.get('role_id')
        try:
            user = User.objects.get(id=user_id)
            role = Role.objects.get(id=role_id) if role_id else None
            assignment, created = UserRoleAssignment.objects.get_or_create(user=user)
            assignment.role = role
            assignment.assigned_by = request.user
            assignment.save()
            messages.success(request, f"Роль {user.username} изменена на {role.name if role else 'Нет роли'}")
        except Exception as e:
            messages.error(request, f"Ошибка: {e}")
        return redirect('admin_roles')
    
    users_with_roles = []
    for user in users:
        assignment = getattr(user, 'role_assignment', None)
        role = assignment.role if assignment else None
        users_with_roles.append({
            'user': user,
            'role': role,
        })
    
    return render(request, 'admin_roles.html', {
        'users': users_with_roles,
        'roles': roles,
    })