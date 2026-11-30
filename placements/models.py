from django.db import models
from django.conf import settings

class HostOrganization(models.Model):
    name = models.CharField(max_length=150)
    location = models.CharField(max_length=150)
    contact = models.CharField(max_length=150)
    email = models.EmailField()
    industry = models.CharField(max_length=150)

    def __str__(self):
        return self.name

class AttachmentApplication(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending","Pending"
        APPROVED = "approved","Approved"
        REJECTED = "rejected","Rejected"

    student_name = models.CharField(max_length=150)
    reg_no = models.CharField(max_length=50)
    course = models.CharField(max_length=100)
    host_organization = models.ForeignKey(
        HostOrganization,
        on_delete=models.PROTECT,
        related_name="applications",
    )
    start_date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="attachment_applications",
    )

    def __str__(self):
        return f"{self.reg_no} - {self.host_organization}"
