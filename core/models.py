from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class FraudTypology(models.Model):
    TYPOLOGY_CHOICES = [
        ('phishing', 'Phishing'),
        ('fake_website', 'Fake Websites & Domain Spoofing'),
        ('social_engineering', 'Social Engineering'),
        ('identity_theft', 'Identity Theft'),
        ('payment_fraud', 'Online Payment Fraud & Account Takeover'),
    ]
    slug = models.CharField(max_length=50, choices=TYPOLOGY_CHOICES, unique=True)
    title = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=50, default='shield-exclamation')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title


class EducationalModule(models.Model):
    typology = models.ForeignKey(FraudTypology, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    content = models.TextField()
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.typology.title} — {self.title}"


class SimulationScenario(models.Model):
    typology = models.ForeignKey(FraudTypology, on_delete=models.CASCADE, related_name='scenarios')
    title = models.CharField(max_length=200)
    scenario_content = models.TextField()
    is_fraudulent = models.BooleanField(default=True)
    fraud_indicators = models.TextField()
    explanation = models.TextField()
    difficulty = models.CharField(max_length=20, choices=[('easy','Easy'),('medium','Medium'),('hard','Hard')], default='medium')
    points = models.PositiveIntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.typology.title}] {self.title}"

    def get_indicators_list(self):
        return [i.strip() for i in self.fraud_indicators.split(',') if i.strip()]


class AssessmentQuestion(models.Model):
    typology = models.ForeignKey(FraudTypology, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=300)
    option_b = models.CharField(max_length=300)
    option_c = models.CharField(max_length=300)
    option_d = models.CharField(max_length=300)
    correct_answer = models.CharField(max_length=1, choices=[('A','A'),('B','B'),('C','C'),('D','D')])
    explanation = models.TextField()

    def __str__(self):
        return self.question_text[:80]


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    pre_assessment_score = models.IntegerField(null=True, blank=True)
    post_assessment_score = models.IntegerField(null=True, blank=True)
    pre_assessment_completed = models.BooleanField(default=False)
    post_assessment_completed = models.BooleanField(default=False)
    total_simulation_score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profile: {self.user.username}"

    def get_improvement(self):
        if self.pre_assessment_score is not None and self.post_assessment_score is not None:
            return self.post_assessment_score - self.pre_assessment_score
        return None

    def modules_completed(self):
        return ModuleProgress.objects.filter(user=self.user, completed=True).count()

    def scenarios_completed(self):
        return SimulationLog.objects.filter(user=self.user).values('scenario').distinct().count()


class ModuleProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='module_progress')
    module = models.ForeignKey(EducationalModule, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'module')


class SimulationLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='simulation_logs')
    scenario = models.ForeignKey(SimulationScenario, on_delete=models.CASCADE)
    user_answer = models.BooleanField()
    is_correct = models.BooleanField()
    points_earned = models.IntegerField(default=0)
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} | {self.scenario.title} | {'Correct' if self.is_correct else 'Wrong'}"


class AssessmentAttempt(models.Model):
    ASSESSMENT_TYPES = [('pre', 'Pre-Assessment'), ('post', 'Post-Assessment')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assessment_attempts')
    assessment_type = models.CharField(max_length=4, choices=ASSESSMENT_TYPES)
    score = models.IntegerField()
    total_questions = models.IntegerField()
    answers = models.JSONField(default=dict)
    completed_at = models.DateTimeField(default=timezone.now)

    def percentage(self):
        if self.total_questions:
            return round((self.score / self.total_questions) * 100)
        return 0


# ─── New: Admin Invitation Tokens ─────────────────────────────────────────────
class AdminInvitation(models.Model):
    email = models.EmailField(unique=True)
    token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    used = models.BooleanField(default=False)
    used_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Invite → {self.email} ({'used' if self.used else 'pending'})"

    def is_valid(self):
        """Token valid for 48 hours."""
        from django.utils import timezone
        delta = timezone.now() - self.created_at
        return not self.used and delta.total_seconds() < 48 * 3600


# ─── New: Contact / Feedback ──────────────────────────────────────────────────
class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"[{self.submitted_at:%Y-%m-%d}] {self.name}: {self.subject}"
