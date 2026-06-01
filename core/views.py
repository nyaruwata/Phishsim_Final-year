import random
import secrets

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.http import JsonResponse

from .models import (
    FraudTypology, EducationalModule, SimulationScenario,
    AssessmentQuestion, UserProfile, ModuleProgress,
    SimulationLog, AssessmentAttempt, AdminInvitation, ContactMessage
)

# ─── Public ────────────────────────────────────────────────────────────────────

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'core/home.html')


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, f'Welcome to PhishSIM, {user.username}! Please complete your pre-assessment first.')
            return redirect('pre_assessment')
    else:
        form = UserCreationForm()
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


# ─── Admin Invitation Flow ─────────────────────────────────────────────────────

def send_admin_invitation(request):
    """
    Send (or resend) a password-set invitation to the admin email.
    Callable from: a button in the admin setup page, or via management command.
    """
    admin_email = getattr(settings, 'ADMIN_EMAIL', 'carlos.nyaruwata@outlook.com')

    # Invalidate previous unused tokens for this email
    AdminInvitation.objects.filter(email=admin_email, used=False).delete()

    token = secrets.token_urlsafe(48)
    AdminInvitation.objects.create(email=admin_email, token=token)

    set_password_url = request.build_absolute_uri(f'/admin-setup/set-password/{token}/')

    subject = "PhishSIM — Set Your Admin Password"
    body = f"""Hello Carlos,

You have been designated as the administrator of the PhishSIM platform.

Click the link below to set your admin password and activate your account:

  {set_password_url}

This link is valid for 48 hours.

If you did not request this, please ignore this email.

— PhishSIM System
Catholic University of Zimbabwe
"""
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [admin_email])
        return True, set_password_url
    except Exception as e:
        return False, str(e)


def admin_setup_page(request):
    """
    Page shown when admin hasn't been configured yet.
    Shows a button to send the invite, or a success message.
    """
    admin_email = getattr(settings, 'ADMIN_EMAIL', 'carlos.nyaruwata@outlook.com')
    pending = AdminInvitation.objects.filter(email=admin_email, used=False).exists()
    sent = False
    error = None
    set_password_url = None

    if request.method == 'POST':
        ok, result = send_admin_invitation(request)
        if ok:
            sent = True
            set_password_url = result
            messages.success(request, f'Invitation sent to {admin_email}!')
        else:
            error = result
            messages.error(request, f'Failed to send email: {result}')

    # Check if admin already exists
    admin_exists = User.objects.filter(email=admin_email, is_superuser=True).exists()

    context = {
        'admin_email': admin_email,
        'pending': pending,
        'sent': sent,
        'error': error,
        'set_password_url': set_password_url,
        'admin_exists': admin_exists,
    }
    return render(request, 'core/admin_setup.html', context)


def admin_set_password(request, token):
    """
    The page the admin visits after clicking the email link.
    Creates (or updates) the admin account with the provided password.
    """
    try:
        invite = AdminInvitation.objects.get(token=token)
    except AdminInvitation.DoesNotExist:
        messages.error(request, 'Invalid or expired invitation link.')
        return redirect('home')

    if not invite.is_valid():
        messages.error(request, 'This invitation link has expired (48 h limit). Please request a new one.')
        return redirect('admin_setup_page')

    error = None
    if request.method == 'POST':
        password = request.POST.get('password', '')
        confirm = request.POST.get('confirm_password', '')

        if len(password) < 8:
            error = 'Password must be at least 8 characters.'
        elif password != confirm:
            error = 'Passwords do not match.'
        else:
            # Create or update the admin user
            user, created = User.objects.get_or_create(
                email=invite.email,
                defaults={'username': 'carlos_admin', 'is_staff': True, 'is_superuser': True}
            )
            if created:
                user.username = 'carlos_admin'
                user.is_staff = True
                user.is_superuser = True
            user.set_password(password)
            user.save()

            # Ensure profile
            UserProfile.objects.get_or_create(user=user)

            # Mark invite as used
            invite.used = True
            invite.used_at = timezone.now()
            invite.save()

            login(request, user)
            messages.success(request, f'Admin account activated! Welcome, {user.username}.')
            return redirect('admin_analytics')

    return render(request, 'core/admin_set_password.html', {'token': token, 'error': error, 'invite': invite})


# ─── Dashboard & Assessments ──────────────────────────────────────────────────

@login_required
def dashboard(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if not profile.pre_assessment_completed:
        return redirect('pre_assessment')
    typologies = FraudTypology.objects.all()
    total_modules = EducationalModule.objects.count()
    total_scenarios = SimulationScenario.objects.count()
    completed_modules = profile.modules_completed()
    completed_scenarios = profile.scenarios_completed()
    recent_logs = SimulationLog.objects.filter(user=request.user).select_related('scenario').order_by('-timestamp')[:5]
    context = {
        'profile': profile,
        'typologies': typologies,
        'total_modules': total_modules,
        'total_scenarios': total_scenarios,
        'completed_modules': completed_modules,
        'completed_scenarios': completed_scenarios,
        'recent_logs': recent_logs,
        'module_pct': int((completed_modules / total_modules * 100) if total_modules else 0),
        'scenario_pct': int((completed_scenarios / total_scenarios * 100) if total_scenarios else 0),
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def pre_assessment(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if profile.pre_assessment_completed:
        return redirect('dashboard')
    questions = list(AssessmentQuestion.objects.all())
    random.shuffle(questions)
    questions = questions[:10]
    if request.method == 'POST':
        score = 0
        answers = {}
        for q in questions:
            user_ans = request.POST.get(f'q_{q.id}', '')
            correct = user_ans.upper() == q.correct_answer.upper()
            if correct:
                score += 1
            answers[str(q.id)] = {'answer': user_ans, 'correct': correct}
        pct = round((score / len(questions)) * 100) if questions else 0
        profile.pre_assessment_score = pct
        profile.pre_assessment_completed = True
        profile.save()
        AssessmentAttempt.objects.create(
            user=request.user, assessment_type='pre',
            score=score, total_questions=len(questions), answers=answers
        )
        messages.success(request, f'Pre-assessment complete! Your baseline score: {pct}%')
        return redirect('dashboard')
    return render(request, 'core/assessment.html', {
        'questions': questions, 'assessment_type': 'pre', 'title': 'Pre-Engagement Assessment'
    })


@login_required
def post_assessment(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if profile.post_assessment_completed:
        return redirect('dashboard')
    questions = list(AssessmentQuestion.objects.all())
    random.shuffle(questions)
    questions = questions[:10]
    if request.method == 'POST':
        score = 0
        answers = {}
        for q in questions:
            user_ans = request.POST.get(f'q_{q.id}', '')
            correct = user_ans.upper() == q.correct_answer.upper()
            if correct:
                score += 1
            answers[str(q.id)] = {'answer': user_ans, 'correct': correct}
        pct = round((score / len(questions)) * 100) if questions else 0
        profile.post_assessment_score = pct
        profile.post_assessment_completed = True
        profile.save()
        AssessmentAttempt.objects.create(
            user=request.user, assessment_type='post',
            score=score, total_questions=len(questions), answers=answers
        )
        improvement = profile.get_improvement()
        msg = f'Post-assessment done! Score: {pct}%.'
        if improvement is not None:
            msg += f' Improvement: {improvement:+}%'
        messages.success(request, msg)
        return redirect('dashboard')
    return render(request, 'core/assessment.html', {
        'questions': questions, 'assessment_type': 'post', 'title': 'Post-Engagement Assessment'
    })


# ─── Modules ──────────────────────────────────────────────────────────────────

@login_required
def module_list(request):
    typologies = FraudTypology.objects.prefetch_related('modules').all()
    completed_ids = set(ModuleProgress.objects.filter(
        user=request.user, completed=True
    ).values_list('module_id', flat=True))
    return render(request, 'core/module_list.html', {
        'typologies': typologies, 'completed_ids': completed_ids
    })


@login_required
def module_detail(request, pk):
    module = get_object_or_404(EducationalModule, pk=pk)
    progress, _ = ModuleProgress.objects.get_or_create(user=request.user, module=module)
    if request.method == 'POST':
        progress.completed = True
        progress.completed_at = timezone.now()
        progress.save()
        messages.success(request, f'Module "{module.title}" marked complete!')
        return redirect('module_list')
    return render(request, 'core/module_detail.html', {'module': module, 'progress': progress})


# ─── Simulations ─────────────────────────────────────────────────────────────

@login_required
def simulation_list(request):
    typologies = FraudTypology.objects.prefetch_related('scenarios').all()
    attempted_ids = set(SimulationLog.objects.filter(
        user=request.user
    ).values_list('scenario_id', flat=True))
    return render(request, 'core/simulation_list.html', {
        'typologies': typologies, 'attempted_ids': attempted_ids
    })


@login_required
def simulation_scenario(request, pk):
    scenario = get_object_or_404(SimulationScenario, pk=pk)
    previous_log = SimulationLog.objects.filter(
        user=request.user, scenario=scenario
    ).order_by('-timestamp').first()
    if request.method == 'POST':
        user_answer = request.POST.get('answer') == 'true'
        is_correct = user_answer == scenario.is_fraudulent
        points = scenario.points if is_correct else 0
        log = SimulationLog.objects.create(
            user=request.user, scenario=scenario,
            user_answer=user_answer, is_correct=is_correct, points_earned=points
        )
        if is_correct:
            profile = request.user.profile
            profile.total_simulation_score += points
            profile.save()
        return render(request, 'core/simulation_result.html', {
            'scenario': scenario, 'log': log,
            'indicators': scenario.get_indicators_list()
        })
    return render(request, 'core/simulation_scenario.html', {
        'scenario': scenario, 'previous_log': previous_log
    })


# ─── Performance ──────────────────────────────────────────────────────────────

@login_required
def performance_dashboard(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    logs = SimulationLog.objects.filter(user=request.user).select_related('scenario__typology')
    correct_count = logs.filter(is_correct=True).count()
    total_count = logs.count()
    accuracy = round((correct_count / total_count * 100) if total_count else 0)
    typology_stats = {}
    for typology in FraudTypology.objects.all():
        t_logs = logs.filter(scenario__typology=typology)
        t_correct = t_logs.filter(is_correct=True).count()
        t_total = t_logs.count()
        typology_stats[typology.title] = {
            'correct': t_correct, 'total': t_total,
            'accuracy': round((t_correct / t_total * 100) if t_total else 0)
        }
    context = {
        'profile': profile,
        'logs': logs.order_by('-timestamp')[:10],
        'accuracy': accuracy,
        'correct_count': correct_count,
        'total_count': total_count,
        'typology_stats': typology_stats,
        'improvement': profile.get_improvement(),
    }
    return render(request, 'core/performance.html', context)


# ─── Admin Analytics ──────────────────────────────────────────────────────────

@login_required
def admin_analytics(request):
    if not request.user.is_staff:
        return redirect('dashboard')

    total_users = User.objects.filter(is_staff=False).count()
    completed_assessments = AssessmentAttempt.objects.count()
    total_simulations = SimulationLog.objects.count()

    profiles = UserProfile.objects.filter(
        pre_assessment_score__isnull=False,
        post_assessment_score__isnull=False
    )
    if profiles.exists():
        improvements = [p.post_assessment_score - p.pre_assessment_score for p in profiles]
        avg_improvement = round(sum(improvements) / len(improvements))
    else:
        avg_improvement = 0

    typology_accuracy = []
    for typology in FraudTypology.objects.all():
        logs = SimulationLog.objects.filter(scenario__typology=typology)
        total = logs.count()
        correct = logs.filter(is_correct=True).count()
        typology_accuracy.append({
            'name': typology.title,
            'total': total,
            'correct': correct,
            'accuracy': round((correct / total * 100) if total else 0),
        })

    user_stats = []
    for u in User.objects.filter(is_staff=False).select_related('profile'):
        try:
            profile = u.profile
            change = profile.get_improvement()
            user_stats.append({
                'username': u.username,
                'email': u.email,
                'pre': profile.pre_assessment_score,
                'post': profile.post_assessment_score,
                'change': change,
                'sim_points': profile.total_simulation_score,
                'joined': u.date_joined,
            })
        except UserProfile.DoesNotExist:
            pass

    scenario_stats = []
    for s in SimulationScenario.objects.all():
        logs = SimulationLog.objects.filter(scenario=s)
        attempts = logs.count()
        correct = logs.filter(is_correct=True).count()
        scenario_stats.append({
            'title': s.title,
            'attempts': attempts,
            'accuracy': round((correct / attempts * 100) if attempts else 0),
            'difficulty': s.difficulty,
        })
    scenario_stats.sort(key=lambda x: x['attempts'], reverse=True)

    recent_activity = SimulationLog.objects.select_related('user', 'scenario').order_by('-timestamp')[:20]
    unread_messages = ContactMessage.objects.filter(is_read=False).count()

    context = {
        'total_users': total_users,
        'completed_assessments': completed_assessments,
        'total_simulations': total_simulations,
        'avg_improvement': avg_improvement,
        'typology_accuracy': typology_accuracy,
        'user_stats': user_stats,
        'scenario_stats': scenario_stats,
        'recent_activity': recent_activity,
        'unread_messages': unread_messages,
    }
    return render(request, 'core/admin_analytics.html', context)


# ─── Certificate ──────────────────────────────────────────────────────────────

@login_required
def certificate(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if not profile.post_assessment_completed:
        messages.warning(request, 'Complete the post-assessment to earn your certificate.')
        return redirect('dashboard')
    improvement = profile.get_improvement() or 0
    context = {
        'profile': profile,
        'improvement': improvement,
        'date': timezone.now().strftime('%B %d, %Y'),
    }
    return render(request, 'core/certificate.html', context)


# ─── Contact ──────────────────────────────────────────────────────────────────

def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        if name and email and subject and message:
            ContactMessage.objects.create(
                name=name, email=email, subject=subject, message=message
            )
            # Notify admin
            try:
                send_mail(
                    f'[PhishSIM Contact] {subject}',
                    f'From: {name} <{email}>\n\n{message}',
                    settings.DEFAULT_FROM_EMAIL,
                    [getattr(settings, 'ADMIN_EMAIL', 'carlos.nyaruwata@outlook.com')]
                )
            except Exception:
                pass
            messages.success(request, 'Your message has been sent!')
            return redirect('contact')
        else:
            messages.error(request, 'All fields are required.')
    return render(request, 'core/contact.html')


@login_required
def inbox(request):
    """Admin inbox for contact messages."""
    if not request.user.is_staff:
        return redirect('dashboard')
    msgs = ContactMessage.objects.order_by('-submitted_at')
    if request.method == 'POST':
        msg_id = request.POST.get('mark_read')
        if msg_id:
            ContactMessage.objects.filter(pk=msg_id).update(is_read=True)
    # Mark all as read when visiting
    msgs.filter(is_read=False).update(is_read=True)
    return render(request, 'core/inbox.html', {'messages_list': msgs})


# ─── AJAX: live leaderboard ───────────────────────────────────────────────────

@login_required
def leaderboard_json(request):
    data = []
    for p in UserProfile.objects.select_related('user').order_by('-total_simulation_score')[:10]:
        data.append({
            'username': p.user.username,
            'score': p.total_simulation_score,
            'modules': p.modules_completed(),
            'scenarios': p.scenarios_completed(),
        })
    return JsonResponse({'leaderboard': data})
