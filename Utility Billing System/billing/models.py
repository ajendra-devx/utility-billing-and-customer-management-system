from django.db import models
from django.utils import timezone
from datetime import timedelta
import random


# ==========================================
# 1. UserAccount Model (Admin / Staff / User)
# ==========================================

class UserAccount(models.Model):

    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('staff', 'Staff'),
        ('user', 'User')
    )

    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other')
    )

    QUALIFICATION_CHOICES = (
        ('Inter', 'Inter'),
        ('Graduate', 'Graduate'),
        ('Post Graduate', 'Post Graduate')
    )

    STAFF_TYPE = (
        ('field', 'Field Staff'),
        ('billing', 'Billing Staff'),
    )

    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)

    email = models.EmailField()
    phone = models.CharField(max_length=15)

    address = models.TextField()

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )

    dob = models.DateField()

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user'
    )

    # Staff Qualification
    qualification = models.CharField(
        max_length=100,
        choices=QUALIFICATION_CHOICES,
        blank=True,
        null=True
    )

    # Staff Type
    staff_type = models.CharField(
        max_length=20,
        choices=STAFF_TYPE,
        blank=True,
        null=True
    )

    # Staff Assigned Area
    assigned_area = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    zone = models.CharField(max_length=100, blank=True, null=True)

    # Staff Active Status
    is_active_staff = models.BooleanField(default=True)

    # Admin approval system
    is_approved = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username


# ==========================================
# 2. Connection Model
# ==========================================

class Connection(models.Model):

    CONNECTION_TYPES = (
        ('electricity', 'Electricity'),
        ('water', 'Water')
    )

    user = models.ForeignKey(
        UserAccount,
        on_delete=models.CASCADE
    )

    connection_type = models.CharField(
        max_length=20,
        choices=CONNECTION_TYPES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    meter_number = models.CharField(max_length=20, unique=True, blank=True)

    def save(self, *args, **kwargs):

        if not self.meter_number:

            prefix = "ELEC" if self.connection_type == "electricity" else "WATR"

            random_number = random.randint(10000, 99999)

            self.meter_number = f"{prefix}{random_number}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.connection_type}"


# ==========================================
# 3. Meter Reading Model
# ==========================================

class MeterReading(models.Model):

    connection = models.ForeignKey(
        Connection,
        on_delete=models.CASCADE
    )

    previous_reading = models.IntegerField()

    current_reading = models.IntegerField()

    reading_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.connection.user.username} - {self.reading_date}"


# ==========================================
# 4. Tariff Model
# ==========================================

class Tariff(models.Model):

    CONNECTION_TYPES = (
        ('electricity', 'Electricity'),
        ('water', 'Water')
    )

    connection_type = models.CharField(
        max_length=20,
        choices=CONNECTION_TYPES
    )

    slab_name = models.CharField(max_length=50)

    min_units = models.IntegerField()

    max_units = models.IntegerField()

    rate_per_unit = models.FloatField()

    def __str__(self):
        return f"{self.connection_type} - {self.slab_name}"


# ==========================================
# 5. Bill Model
# ==========================================

class Bill(models.Model):

    STATUS_CHOICES = (
        ('Paid', 'Paid'),
        ('Unpaid', 'Unpaid')
    )

    connection = models.ForeignKey(
        Connection,
        on_delete=models.CASCADE
    )

    units = models.IntegerField()

    amount = models.FloatField()

    gst = models.FloatField()

    surcharge = models.FloatField(default=0)

    total = models.FloatField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Unpaid"
    )

    bill_date = models.DateField(auto_now_add=True)

    due_date = models.DateField(blank=True, null=True)

    def save(self, *args, **kwargs):

        if not self.due_date:
            self.due_date = timezone.now().date() + timedelta(days=15)

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.connection.user.username} - {self.bill_date}"


# ==========================================
# 6. Payment Model
# ==========================================

class Payment(models.Model):

    bill = models.ForeignKey(
        Bill,
        on_delete=models.CASCADE
    )

    payment_mode = models.CharField(max_length=50)

    payment_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.bill.connection.user.username} - {self.payment_date}"


# ==========================================
# 7. Complaint Model
# ==========================================

class Complaint(models.Model):

    STATUS_CHOICES = (
        ('Open', 'Open'),
        ('In Progress', 'In Progress'),
        ('Resolved', 'Resolved')
    )

    user = models.ForeignKey(
        UserAccount,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=200)

    description = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Open'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.title}"