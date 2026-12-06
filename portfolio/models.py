from datetime import timedelta
import uuid

from django.conf import settings
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone


class ComplaintTicket(models.Model):
    class Category(models.TextChoices):
        FIBER = "fiber", "Fiber Cut"
        WIFI = "wifi", "WIFI Problem"
        ROUTER_CONFIG = "router_config", "Router Configuration"
        BILLING = "billing", "Billing Issue"
        ONU = "onu", "ONU Faulty"
        LINK_DOWN = "link_down", "Link Down"
        ROUTER = "router", "Router Problem"
        PASSWORD = "password", "Password Change"
        SHIFTING = "shifting", "Shifting"
        INSTALLATION = "installation", "Installation"
        GAMING = "gaming", "Gaming Problem"
        WEBSITE = "website", "Website Problem"
        BANDWIDTH = "bandwidth", "Bandwidth Problem"
        BROWSING = "browsing", "Browsing Problem"
        PON_DOWN = "pon_down", "PON Down"
        OLT = "olt", "OLT Problem / Malfunction"
        CORE_ROUTER = "core_router", "Core Router Problem / Malfunction"
        IIG = "iig", "IIG Issue"
        PPPOE = "pppoe", "PPPoE / Authentication"
        SLOW = "slow", "Slow Internet"
        ISP = "isp", "ISP / Upstream"
        OTHER = "other", "Other"

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SOLVED = "solved", "TKI Solved"
        CANCELLED = "cancelled", "Cancelled"

    class Dependency(models.TextChoices):
        TECHNICIAN = "technician", "Technician"
        ISP = "isp", "ISP"
        SUPPORT = "support_engineer", "Support Engineer"
        NOC = "noc_engineer", "NOC Engineer"
        CUSTOMER = "customer", "Customer"
        OTHER_TEAM = "manor_other_team", "Manor Other Team"

    class SupportEngineer(models.TextChoices):
        ABIR = "abir", "Abir"
        FARUK = "faruk", "Faruk"
        PRODOSH = "prodosh", "Prodosh"
        RUKUNUZZAMAN = "rukunuzzaman", "Rukunuzzaman"

    class NocEngineer(models.TextChoices):
        FARZANA = "farzana", "Farzana"
        HASAN = "hasan", "Hasan"
        JEWEL = "jewel", "Jewel"
        RIAZ = "riaz", "Riaz"

    class StatusType(models.TextChoices):
        NEW = "new", "New"
        FOLLOW_UP = "follow_up", "Follow-up"
        REPEAT = "repeat", "Repeat"

    class SupportType(models.TextChoices):
        PHONE = "phone", "Phone Support"
        FIELD = "field", "Field Support"
        NOC = "noc", "NOC Support"

    class RepeatReason(models.TextChoices):
        CUSTOMER = "customer", "Customer-related"
        ENGINEER = "engineer", "Engineer-related"
        DEPENDENCY = "dependency", "External dependency"
        OTHER = "other", "Other / Under review"

    class ReceivedBy(models.TextChoices):
        ABIR = "abir", "Abir"
        FARUK = "faruk", "Faruk"
        PRODOSH = "prodosh", "Prodosh"
        RUKUNUZZAMAN = "rukunuzzaman", "Rukunuzzaman"
        HASAN = "hasan", "Hasan"
        JEWEL = "jewel", "Jewel"
        RIAZ = "riaz", "Riaz"
        FARZANA = "farzana", "Farzana"

    tki_id = models.CharField(max_length=40, unique=True, validators=[
        RegexValidator(r"^[A-Za-z0-9._/-]+$", "Use letters, numbers, dot, slash, underscore or hyphen only.")
    ])
    client_id = models.CharField(max_length=40, db_index=True)
    opened_at = models.DateTimeField()
    category = models.CharField(max_length=24, choices=Category.choices, default=Category.OTHER)
    priority = models.CharField(max_length=12, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.PENDING, db_index=True)
    status_type = models.CharField(max_length=12, choices=StatusType.choices, default=StatusType.NEW, db_index=True)
    dependency = models.CharField(max_length=24, choices=Dependency.choices, blank=True, db_index=True)
    higher_level_noc = models.CharField(max_length=20, choices=NocEngineer.choices, blank=True, db_index=True)
    received_by = models.CharField(max_length=24, choices=ReceivedBy.choices, blank=True, db_index=True)
    support_by = models.CharField(max_length=24, choices=ReceivedBy.choices, blank=True, db_index=True)
    support_type = models.CharField(max_length=12, choices=SupportType.choices, default=SupportType.PHONE, db_index=True)
    visited_by = models.CharField(max_length=24, choices=ReceivedBy.choices, blank=True, db_index=True)
    field_support_engineer = models.CharField(max_length=24, choices=SupportEngineer.choices, blank=True, db_index=True)
    field_support_done = models.BooleanField(default=False, db_index=True, help_text="Selected field engineer completed support")
    noc_field_visit_done = models.BooleanField(default=False, db_index=True, help_text="Selected NOC engineer completed a field visit")
    remarks = models.TextField(blank=True, help_text="Latest/last operational comment")
    attention = models.BooleanField(default=False, db_index=True)
    isp_related = models.BooleanField(default=False)
    complaint = models.TextField()
    assigned_engineer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned_tickets")
    support_assigned_at = models.DateTimeField(null=True, blank=True)
    findings = models.TextField(blank=True)
    troubleshooting = models.TextField(blank=True)
    resolution = models.TextField(blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    sla_hours = models.PositiveSmallIntegerField(default=4, help_text="SLA target in hours; can be overridden per ticket.")
    dependency_started_at = models.DateTimeField(null=True, blank=True)
    dependency_paused_seconds = models.PositiveBigIntegerField(default=0)
    repeat_reason = models.CharField(max_length=20, choices=RepeatReason.choices, blank=True)
    repeat_note = models.TextField(blank=True)
    repeat_engineer = models.CharField(max_length=24, choices=ReceivedBy.choices, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="created_tickets")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-opened_at", "-id")
        indexes = [models.Index(fields=("client_id", "opened_at"), name="tki_client_opened_idx")]

    def __str__(self):
        return f"{self.tki_id} · {self.client_id}"

    @property
    def engineer_support(self):
        return bool(self.field_support_engineer or self.assigned_engineer_id)

    @staticmethod
    def default_sla_hours(category, support_type="phone"):
        if category == "fiber":
            return 4
        if support_type == "phone":
            return 1
        if category in {"password", "billing"}:
            return 1
        if category in {"wifi", "gaming", "website", "browsing", "bandwidth", "slow"}:
            return 2
        if category in {"router", "router_config", "onu", "link_down", "pon_down"}:
            return 3
        if category in {"installation", "shifting"}:
            return 24
        return 4

    def elapsed_sla_seconds(self, at=None):
        at = at or timezone.now()
        end = self.resolved_at or at
        total = max(0, int((end - self.opened_at).total_seconds()))
        paused = self.dependency_paused_seconds
        if self.dependency and self.dependency_started_at:
            paused += max(0, int((end - self.dependency_started_at).total_seconds()))
        return max(0, total - paused)

    @property
    def sla_breached(self):
        return self.elapsed_sla_seconds() > self.sla_hours * 3600

    @property
    def sla_elapsed_display(self):
        minutes = self.elapsed_sla_seconds() // 60
        return f"{minutes // 60}h {minutes % 60}m"

    @property
    def aging(self):
        end = self.resolved_at or timezone.now()
        delta = max(end - self.opened_at, timedelta())
        days, remainder = divmod(int(delta.total_seconds()), 86400)
        hours, _ = divmod(remainder, 3600)
        return f"{days}d {hours}h" if days else f"{hours}h"

    def save(self, *args, **kwargs):
        now = timezone.now()
        # Only flag the newly logged repeat, not the original ticket when it is edited.
        if self._state.adding and self.client_id and self.opened_at:
            duplicates = type(self).objects.filter(
                client_id__iexact=self.client_id,
                opened_at__year=self.opened_at.year,
                opened_at__month=self.opened_at.month,
            )
            if self.pk:
                duplicates = duplicates.exclude(pk=self.pk)
            if duplicates.exists():
                self.status_type = self.StatusType.REPEAT
                if not self.repeat_reason:
                    self.repeat_reason = self.RepeatReason.OTHER
                if "Auto-flagged: repeated Client ID" not in self.repeat_note:
                    self.repeat_note = (self.repeat_note + "\n" if self.repeat_note else "") + "Auto-flagged: repeated Client ID in the same month; classify reason."
        if not self.sla_hours:
            self.sla_hours = self.default_sla_hours(self.category)
        if self.pk:
            old = type(self).objects.filter(pk=self.pk).only("dependency", "dependency_started_at", "dependency_paused_seconds", "status", "resolved_at").first()
            if old:
                was_paused = bool(old.dependency and old.dependency_started_at)
                is_paused = bool(self.dependency)
                if is_paused and not was_paused:
                    self.dependency_started_at = now
                elif was_paused and not is_paused:
                    pause_end = self.resolved_at or now
                    self.dependency_paused_seconds = old.dependency_paused_seconds + max(
                        0, int((pause_end - old.dependency_started_at).total_seconds())
                    )
                    self.dependency_started_at = None
                elif is_paused:
                    self.dependency_started_at = old.dependency_started_at or now
        elif self.dependency:
            self.dependency_started_at = now
        if self.status == self.Status.SOLVED and not self.resolved_at:
            self.resolved_at = now
        elif self.status != self.Status.SOLVED:
            self.resolved_at = None
        super().save(*args, **kwargs)


class TicketActivity(models.Model):
    ticket = models.ForeignKey(ComplaintTicket, on_delete=models.CASCADE, related_name="activities")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=120)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.ticket.tki_id}: {self.action}"


class OLTDevice(models.Model):
    VENDOR_CHOICES = [("huawei", "Huawei"), ("vsol", "VSOL"), ("cdata", "CDATA"), ("zte", "ZTE"), ("other", "Other")]
    identifier = models.SlugField(max_length=80, unique=True)
    name = models.CharField(max_length=120)
    vendor = models.CharField(max_length=40, choices=VENDOR_CHOICES, default="other")
    location = models.CharField(max_length=160, blank=True)
    management_ip = models.GenericIPAddressField(blank=True, null=True)
    pon_port_count = models.PositiveSmallIntegerField(default=0)
    is_enabled = models.BooleanField(default=True)
    last_seen = models.DateTimeField(blank=True, null=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return f"{self.name} ({self.get_vendor_display()})"


class ONUStatus(models.Model):
    class Status(models.TextChoices):
        ONLINE = "online", "Online"
        OFFLINE = "offline", "Offline"
        UNKNOWN = "unknown", "Unknown"

    olt = models.ForeignKey(OLTDevice, on_delete=models.CASCADE, related_name="onus")
    onu_id = models.CharField(max_length=100)
    pon_port = models.CharField(max_length=40, blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.UNKNOWN, db_index=True)
    serial_number = models.CharField(max_length=100, blank=True)
    last_seen = models.DateTimeField(blank=True, null=True)
    status_changed_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("olt__name", "pon_port", "onu_id")
        constraints = [models.UniqueConstraint(fields=("olt", "onu_id"), name="unique_onu_per_olt")]

    def __str__(self):
        return f"{self.olt.identifier} / {self.onu_id} ({self.status})"


class OLTEvent(models.Model):
    class EventType(models.TextChoices):
        ONLINE = "online", "Online"
        OFFLINE = "offline", "Offline"

    olt = models.ForeignKey(OLTDevice, on_delete=models.CASCADE, related_name="events")
    onu_id = models.CharField(max_length=100)
    pon_port = models.CharField(max_length=40, blank=True)
    event_type = models.CharField(max_length=12, choices=EventType.choices)
    occurred_at = models.DateTimeField(db_index=True)
    details = models.CharField(max_length=240, blank=True)

    class Meta:
        ordering = ("-occurred_at",)

    def __str__(self):
        return f"{self.olt.name} {self.onu_id}: {self.event_type} at {self.occurred_at}"


# Public IELTS learning hub content. Owner-managed through the private portfolio panel.
class IELTSNotice(models.Model):
    student = models.ForeignKey("attendance.StudentProfile", null=True, blank=True, on_delete=models.CASCADE, related_name="personal_notices", help_text="Leave empty to publish to all students in the selected course")
    course = models.CharField(max_length=40, default="IELTS", db_index=True, help_text="Only students enrolled in this course can access this content")
    title = models.CharField(max_length=180)
    message = models.TextField()
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return self.title


class IELTSMaterial(models.Model):
    course = models.CharField(max_length=40, default="IELTS", db_index=True, help_text="Only students enrolled in this course can access this content")
    class Category(models.TextChoices):
        GENERAL = "general", "General"
        GRAMMAR = "grammar", "Grammar"
        SPEAKING = "speaking", "Speaking"
        WRITING = "writing", "Writing"
        READING = "reading", "Reading"
        LISTENING = "listening", "Listening"

    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=16, choices=Category.choices, default=Category.GENERAL)
    resource_url = models.URLField(blank=True)
    file = models.FileField(upload_to="ielts/materials/", blank=True)
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("category", "-created_at")

    def __str__(self):
        return self.title


class IELTSLesson(models.Model):
    course = models.CharField(max_length=40, default="IELTS", db_index=True, help_text="Only students enrolled in this course can access this content")
    title = models.CharField(max_length=180)
    skill = models.CharField(max_length=16, choices=IELTSMaterial.Category.choices, default=IELTSMaterial.Category.GENERAL)
    summary = models.CharField(max_length=280, blank=True)
    content = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("order", "title")

    def __str__(self):
        return self.title


class IELTSPracticeSet(models.Model):
    course = models.CharField(max_length=40, default="IELTS", db_index=True, help_text="Only students enrolled in this course can access this content")
    class Skill(models.TextChoices):
        READING = "reading", "Reading"
        WRITING = "writing", "Writing"
        SPEAKING = "speaking", "Speaking"
        LISTENING = "listening", "Listening"

    title = models.CharField(max_length=180)
    skill = models.CharField(max_length=12, choices=Skill.choices, db_index=True)
    instructions = models.TextField(blank=True)
    time_minutes = models.PositiveSmallIntegerField(default=20)
    # Admin supplies original IELTS-style questions and answer keys as JSON.
    questions = models.JSONField(default=list, blank=True)
    is_published = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("skill", "-created_at")

    def __str__(self):
        return f"{self.get_skill_display()} · {self.title}"


class IELTSPracticeAttempt(models.Model):
    student_profile = models.ForeignKey("attendance.StudentProfile", null=True, blank=True, on_delete=models.SET_NULL, related_name="practice_attempts")
    practice = models.ForeignKey(IELTSPracticeSet, on_delete=models.CASCADE, related_name="attempts")
    student_name = models.CharField(max_length=100)
    student_roll = models.CharField(max_length=40, blank=True)
    answers = models.JSONField(default=dict)
    objective_score = models.PositiveSmallIntegerField(null=True, blank=True)
    total_objective = models.PositiveSmallIntegerField(null=True, blank=True)
    ai_score = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    ai_feedback = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-submitted_at",)

    def __str__(self):
        return f"{self.student_name} · {self.practice.title}"


class IELTSAttendance(models.Model):
    class_date = models.DateField(db_index=True)
    batch = models.CharField(max_length=100, default="IELTS")
    topic = models.CharField(max_length=180, blank=True)
    # Entries contain only student display name/roll and attendance status.
    roster = models.JSONField(default=list, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-class_date", "batch")
        constraints = [models.UniqueConstraint(fields=("class_date", "batch"), name="unique_ielts_attendance_batch_date")]

    def __str__(self):
        return f"{self.batch} · {self.class_date}"


class IELTSAssignment(models.Model):
    course = models.CharField(max_length=40, default="IELTS", db_index=True, help_text="Only students enrolled in this course can access this content")
    target_student = models.ForeignKey("attendance.StudentProfile", null=True, blank=True, on_delete=models.CASCADE, related_name="individual_ielts_assignments", help_text="When set, this assignment is visible only to the selected student. Leave empty for course-wide assignments.")
    module_name = models.CharField(max_length=120, blank=True, default="")
    title = models.CharField(max_length=180)
    instructions = models.TextField()
    time_minutes = models.PositiveSmallIntegerField(default=40, help_text="IELTS writing task duration in minutes")
    min_words = models.PositiveSmallIntegerField(default=250, help_text="Minimum required word count")
    max_words = models.PositiveSmallIntegerField(default=350, help_text="Maximum permitted word count")
    deadline = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return self.title


class IELTSAssignmentSubmission(models.Model):
    receipt_code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, db_index=True)
    student_profile = models.ForeignKey("attendance.StudentProfile", null=True, blank=True, on_delete=models.SET_NULL, related_name="ielts_submissions")
    assignment = models.ForeignKey(IELTSAssignment, on_delete=models.CASCADE, related_name="submissions")
    student_name = models.CharField(max_length=100)
    student_roll = models.CharField(max_length=40, blank=True)
    answer_text = models.TextField(blank=True)
    corrected_answer = models.TextField(blank=True, help_text="Teacher's corrected version for side-by-side word comparison")
    word_count = models.PositiveIntegerField(default=0)
    elapsed_seconds = models.PositiveIntegerField(null=True, blank=True)
    STATUS_CHOICES = (("in_progress", "In Progress"), ("submitted", "Submitted"), ("failed", "Failed"))
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="submitted", db_index=True)
    paste_attempts = models.PositiveSmallIntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    failed_reason = models.TextField(blank=True)
    file = models.FileField(upload_to="ielts/assignments/", blank=True)
    teacher_feedback = models.TextField(blank=True)
    teacher_strengths = models.TextField(blank=True)
    teacher_improvements = models.TextField(blank=True)
    corrected_sentences = models.TextField(blank=True, help_text="Teacher-written sentence corrections and explanations")
    # Backward-compatible structured annotations for individual answer fragments.
    marked_fragments = models.JSONField(default=list, blank=True)
    score = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    task_response_band = models.DecimalField(max_digits=2, decimal_places=1, null=True, blank=True)
    coherence_cohesion_band = models.DecimalField(max_digits=2, decimal_places=1, null=True, blank=True)
    lexical_resource_band = models.DecimalField(max_digits=2, decimal_places=1, null=True, blank=True)
    grammatical_range_band = models.DecimalField(max_digits=2, decimal_places=1, null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    @property
    def overall_band_score(self):
        from decimal import Decimal, ROUND_HALF_UP
        bands = [
            value for value in (
                self.task_response_band, self.coherence_cohesion_band,
                self.lexical_resource_band, self.grammatical_range_band,
            ) if value is not None
        ]
        if len(bands) != 4:
            return None
        average = sum((Decimal(value) for value in bands), Decimal("0")) / Decimal("4")
        return (average * 2).quantize(Decimal("1"), rounding=ROUND_HALF_UP) / 2

    class Meta:
        ordering = ("-submitted_at",)

    def __str__(self):
        return f"{self.student_name} · {self.assignment.title}"


class ManagedCourse(models.Model):
    STATUS_CHOICES = (("draft", "Draft"), ("published", "Published"))
    DIFFICULTY_CHOICES = (("beginner", "Beginner"), ("intermediate", "Intermediate"), ("advanced", "Advanced"))

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    category = models.CharField(max_length=100, db_index=True)
    short_description = models.CharField(max_length=280)
    description = models.TextField(blank=True)
    instructor = models.CharField(max_length=120, blank=True, default="Hasan")
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default="beginner")
    duration = models.CharField(max_length=80, blank=True)
    language = models.CharField(max_length=40, default="English")
    thumbnail_url = models.URLField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="draft", db_index=True)
    featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-featured", "-updated_at")

    def __str__(self):
        return self.title


class ManagedCourseModule(models.Model):
    course = models.ForeignKey(ManagedCourse, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=180)
    description = models.CharField(max_length=280, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "id")

    def __str__(self):
        return f"{self.course.title} · {self.title}"


class ManagedCourseLesson(models.Model):
    CONTENT_CHOICES = (("article", "Article"), ("video", "Video"), ("resource", "Resource"), ("code", "Code"))
    module = models.ForeignKey(ManagedCourseModule, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=180)
    summary = models.CharField(max_length=280, blank=True)
    content_type = models.CharField(max_length=12, choices=CONTENT_CHOICES, default="article")
    content = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
    resource_url = models.URLField(blank=True)
    resource_label = models.CharField(max_length=120, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("order", "id")

    def __str__(self):
        return f"{self.module.title} · {self.title}"
