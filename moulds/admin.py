from functools import partial
import structlog
from django.db import transaction
from structlog.contextvars import bound_contextvars
from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Mould

logger = structlog.get_logger(__name__)

@admin.register(Mould)
class MouldAdmin(ModelAdmin):
    list_display = (
        "number",
        "name",
        "maker",
        "cavities_total",
        "cavities_active",
        "condition",
        "total_closures",
    )

    search_fields = (
        "number",
        "name",
        "maker",
        "owner",
    )

    list_filter = (
        "condition",
        "maker",
    )

    readonly_fields = (
        "total_closures",
    )

    
    fieldsets = (
        (
            "General Information",
            {
                 "classes": ["tab"],
                 "fields": (
                     "number",
                     "name",
                     "manufacture_year",
                     "maker",
                     "owner",
                ),
            },
        ),
        (
            "Dimensions and Weight",
             {
                "classes": ["tab"],
                "fields": (
                    "clamping_force",
                    ("width", "overall_width"),
                    ("length", "overall_length"),
                    "height",
                    ("moving_side_weight", "fix_side_weight"),
                    "total_weight",
                ),
            },
        ),
        (
            "Construction",
            {   "classes": ["tab"],
                "fields": (
                    ("ejector", "unscrewing"),
                    ("hot_runner_nozzles", "hot_runner_brand"),
                    (
                        "pneumatic_core_fix_side",
                        "pneumatic_core_moving_side",
                    ),
                    (
                        "hydraulic_core_fix_side",
                        "hydraulic_core_moving_side",
                    ),
                    ("servo_core_moving_side", "imm_nozzle"),
                ),
            },
        ),
        (
            "Production Parameters",
            {
                "classes": ["tab"],
                "fields": (
                    "cavities_total",
                    "cavities_active",
                    "nominal_cycle_time",
                    "part_weight",
                    "injection_weight",
                ),
            },
        ),
        (
            "Counters and Condition",
            {   "classes": ["tab"],
                "fields": (
                    "initial_closures",
                    "total_closures",
                    "condition",
                    "comments",
                ),
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        actor = {
            "user_id": request.user.pk,
            "username": request.user.get_username(),
        }

        with transaction.atomic():
            if change:
                previous = Mould.objects.select_for_update().get(pk=obj.pk)

            with bound_contextvars(**actor):
                super().save_model(request, obj, form, change)

            if change:
                changes = {}
                for field in Mould._meta.concrete_fields:
                    old_value = getattr(previous, field.attname)
                    new_value = getattr(obj, field.attname)
                    if old_value != new_value:
                        changes[field.name] = {"old": old_value, "new": new_value}

                if changes:
                    transaction.on_commit(
                        partial(
                            logger.info,
                            "mould_updated",
                            mould_id=obj.pk,
                            mould_number=obj.number,
                            changes=changes,
                            **actor,
                        )
                    )
            else:
                transaction.on_commit(
                    partial(
                        logger.info,
                        "mould_created",
                        mould_id=obj.pk,
                        mould_number=obj.number,
                        **actor,
                    )
                )

    def delete_model(self, request, obj):
        mould_id = obj.pk
        mould_number = obj.number

        with transaction.atomic():
            super().delete_model(request, obj)
            self._log_deleted_mould(request, mould_id, mould_number)

    def delete_queryset(self, request, queryset):
        with transaction.atomic():
            moulds = list(
                queryset.select_for_update().values_list("pk", "number")
            )
            super().delete_queryset(request, queryset)
            for mould_id, mould_number in moulds:
                self._log_deleted_mould(request, mould_id, mould_number)

    def _log_deleted_mould(self, request, mould_id, mould_number):
        transaction.on_commit(
            partial(
                logger.info,
                "mould_deleted",
                mould_id=mould_id,
                mould_number=mould_number,
                user_id=request.user.pk,
                username=request.user.get_username(),
            )
        )
