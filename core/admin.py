from django.contrib import admin
from .models import (FraudTypology, EducationalModule, SimulationScenario,
                     AssessmentQuestion, UserProfile, SimulationLog,
                     AssessmentAttempt, ModuleProgress, AdminInvitation, ContactMessage)

admin.site.site_header = "PhishSIM Administration"
admin.site.site_title = "PhishSIM Admin"
admin.site.index_title = "PhishSIM Dashboard"

@admin.register(FraudTypology)
class FraudTypologyAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'order']
    list_editable = ['order']

@admin.register(EducationalModule)
class EducationalModuleAdmin(admin.ModelAdmin):
    list_display = ['title', 'typology', 'order']
    list_filter = ['typology']
    search_fields = ['title']

@admin.register(SimulationScenario)
class SimulationScenarioAdmin(admin.ModelAdmin):
    list_display = ['title', 'typology', 'difficulty', 'is_fraudulent', 'points']
    list_filter = ['typology', 'difficulty', 'is_fraudulent']
    search_fields = ['title']

@admin.register(AssessmentQuestion)
class AssessmentQuestionAdmin(admin.ModelAdmin):
    list_display = ['question_text', 'typology', 'correct_answer']
    list_filter = ['typology']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'pre_assessment_score', 'post_assessment_score', 'total_simulation_score']
    readonly_fields = ['created_at']

@admin.register(SimulationLog)
class SimulationLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'scenario', 'is_correct', 'points_earned', 'timestamp']
    list_filter = ['is_correct']
    date_hierarchy = 'timestamp'

@admin.register(AssessmentAttempt)
class AssessmentAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'assessment_type', 'score', 'total_questions', 'completed_at']
    list_filter = ['assessment_type']

@admin.register(AdminInvitation)
class AdminInvitationAdmin(admin.ModelAdmin):
    list_display = ['email', 'created_at', 'used', 'used_at']
    readonly_fields = ['token', 'created_at', 'used_at']

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'submitted_at', 'is_read']
    list_filter = ['is_read']
    readonly_fields = ['submitted_at']
