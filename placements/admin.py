from django.contrib import admin

from .models import AttachmentApplication, HostOrganization

@admin.register(HostOrganization)
class HostOrganizationAdmin(admin.ModelAdmin):
    list_display = ("name","location","industry","contact","email")
    search_fields = ("name","location","industry")
    list_filter = ("industry",)

@admin.register(AttachmentApplication)
class AttachmentApplicationAdmin(admin.ModelAdmin):
    list_display = ("student_name","reg_no","course","host_organization","start_date","status")
    search_fields = ("student_name", "reg_no", "host_organization__name")
    list_filter = ("status","host_organization")
    list_editable = ("status",)
