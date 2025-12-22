from django.contrib import admin

from shipping.models import Location, User, Shipment


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "first_name", "last_name", "is_staff")
    search_fields = ("username", "email", "first_name", "last_name")
    list_filter = ("is_staff", "is_superuser", "is_active")

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related()

    def save_model(self, request, obj, form, change):
        password = form.cleaned_data.get("password")
        if password:
            obj.set_password(password)
        super().save_model(request, obj, form, change)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "type", "city", "country")
    search_fields = ("name", "city", "country")
    list_filter = ("type",)
    exclude = ("deleted_at",)


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ("id", "status", "shipped_date", "delivered_date")
    search_fields = ("id", "status")
    list_filter = ("status",)
    exclude = ("deleted_at",)
