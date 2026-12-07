
from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver


GROUP_PERMISSIONS = {
    "Hikers": [
        ("activities", "view_activity"),
        ("favorites", "add_favorite"),
        ("favorites", "view_favorite"),
        ("locations", "view_location"),
        ("trails", "view_trail"),
    ],
    "Trail Managers": [
        ("activities", "view_activity"),

        ("locations", "add_location"),
        ("locations", "change_location"),
        ("locations", "delete_location"),
        ("locations", "view_location"),

        ("trails", "add_category"),
        ("trails", "change_category"),
        ("trails", "delete_category"),
        ("trails", "view_category"),

        ("trails", "add_feature"),
        ("trails", "change_feature"),
        ("trails", "delete_feature"),
        ("trails", "view_feature"),

        ("trails", "add_trail"),
        ("trails", "change_trail"),
        ("trails", "delete_trail"),
        ("trails", "view_trail"),
    ],
}


@receiver(post_migrate)
def setup_groups_and_permissions(sender, **kwargs):
    permissions = {}

    for group_name, permission_list in GROUP_PERMISSIONS.items():
        group_permissions = []

        for app_label, codename in permission_list:
            permission = Permission.objects.filter(
                content_type__app_label=app_label,
                codename=codename,
            ).first()

            if permission is None:
                return

            group_permissions.append(permission)

        permissions[group_name] = group_permissions

    for group_name, group_permissions in permissions.items():
        group, _ = Group.objects.get_or_create(name=group_name)
        group.permissions.set(group_permissions)
