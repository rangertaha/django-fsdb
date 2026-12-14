from django.db import models
from django.db.models.signals import m2m_changed, post_delete, post_save, pre_delete, pre_save
from django.dispatch import receiver
from django.template.defaultfilters import slugify
from django.utils.translation import gettext_lazy as _

FILE_TYPES = (
    ("dir", "Directory"),
    ("pfile", "Physical File"),
    ("vfile", "Virtual File"),
    ("link", "Link"),
)

ICONS = (
    ("fa-linux", "Linux"),
    ("fa-windows ", "Windows"),
    ("fa-apple", "Apple"),
    ("fa-firefox", "Firefox"),
    ("fa-chrome ", "Chrome"),
    ("fa-internet-explorer", "Internet Explorer"),
    ("fa-file", "Physical File"),
    ("fa-file-o", "Virtual File"),
    ("fa-folder", "Folder"),
    ("fa-folder-o", "Folder White"),
)

EXTENSIONS = (
    ("pdf", ".pdf"),
    ("txt", ".txt"),
    ("sqlite", ".sqlite"),
    ("json", ".json"),
    ("db", ".db"),
    ("dat", ".dat"),
)


class Subscriber(models.Model):
    """A name and email address."""

    name = models.CharField(max_length=132, blank=True, null=True)
    email = models.CharField(max_length=132, blank=True, null=True, unique=True)

    def __str__(self) -> str:
        return self.name or self.email or ""


class CountedModel(models.Model):
    """Base for models with a cached ``count`` of their files."""

    count: models.IntegerField

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        # count is owned by the signals below; a full save of an object loaded
        # earlier would write back a stale value.
        if self.pk is not None and not self._state.adding and kwargs.get("update_fields") is None:
            kwargs["update_fields"] = [
                f.name
                for f in self._meta.concrete_fields
                if not f.primary_key and f.name != "count"
            ]
        super().save(*args, **kwargs)

    def update_count(self) -> None:
        """Recount this record's files and store the result in ``count``."""
        self.count = self.files.count()  # type: ignore[attr-defined]
        type(self)._default_manager.filter(pk=self.pk).update(count=self.count)


class System(CountedModel):
    """An operating system or platform that files belong to."""

    name = models.CharField(max_length=32, blank=True, null=True, unique=True)
    slug = models.SlugField(max_length=32, blank=True, null=True, unique=True)
    icon = models.CharField(max_length=32, choices=ICONS, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    count = models.IntegerField(default=0)

    def __str__(self) -> str:
        return self.name or ""


class Application(CountedModel):
    """An application that uses or creates files."""

    name = models.CharField(max_length=32, blank=True, null=True, unique=True)
    version = models.CharField(max_length=32, blank=True, null=True)
    icon = models.CharField(max_length=32, choices=ICONS, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    count = models.IntegerField(default=0)

    def __str__(self) -> str:
        return ":".join(part for part in (self.name, self.version) if part)


class Category(CountedModel):
    """A ranked group of files, such as logs or credentials."""

    rank = models.IntegerField(blank=True, null=True)
    slug = models.SlugField(max_length=32, blank=True, null=True, unique=True)
    name = models.CharField(max_length=32, blank=True, null=True, unique=True)
    icon = models.CharField(max_length=32, choices=ICONS, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    count = models.IntegerField(default=0)

    class Meta:
        ordering = ("-rank",)
        verbose_name_plural = "Categories"

    def __str__(self) -> str:
        return self.name or ""


class File(models.Model):
    """A file or directory path, with its rank, system, applications and categories."""

    rank = models.IntegerField(blank=True, null=True)
    type = models.CharField(max_length=48, choices=FILE_TYPES, blank=True, null=True)
    icon = models.CharField(max_length=32, choices=ICONS, blank=True, null=True)
    system = models.ForeignKey(
        System, on_delete=models.CASCADE, blank=True, null=True, related_name="files"
    )
    applications = models.ManyToManyField(Application, blank=True, related_name="files")
    categories = models.ManyToManyField(Category, blank=True, related_name="files")
    permissions = models.CharField(max_length=512, blank=True, null=True)
    path = models.CharField(max_length=512, blank=True, null=True, db_index=True)
    name = models.CharField(max_length=512, blank=True, null=True, db_index=True)
    extensions = models.CharField(max_length=512, choices=EXTENSIONS, blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    # Metadata
    created = models.DateTimeField(_("Created"), auto_now_add=True)
    updated = models.DateTimeField(_("Updated"), auto_now=True)
    active = models.BooleanField(_("Active"), default=False)

    class Meta:
        ordering = ("-rank",)

    def __str__(self) -> str:
        return self.path or self.name or ""


def _update_counts(model, pks):
    for obj in model.objects.filter(pk__in=pks):
        obj.update_count()


@receiver(pre_save, sender=File)
def remember_previous_system(sender, instance, **kwargs):
    instance._previous_system_id = (
        File.objects.filter(pk=instance.pk).values_list("system_id", flat=True).first()
        if instance.pk
        else None
    )


@receiver(post_save, sender=File)
def update_system_count(sender, instance, created, **kwargs):
    previous = getattr(instance, "_previous_system_id", None)
    if not created and previous == instance.system_id:
        return
    _update_counts(System, {previous, instance.system_id} - {None})


@receiver(pre_delete, sender=File)
def remember_file_relations(sender, instance, **kwargs):
    instance._related_pks = (
        list(instance.applications.values_list("pk", flat=True)),
        list(instance.categories.values_list("pk", flat=True)),
    )


@receiver(post_delete, sender=File)
def update_counts_after_delete(sender, instance, **kwargs):
    if instance.system_id is not None:
        _update_counts(System, [instance.system_id])
    applications, categories = getattr(instance, "_related_pks", ([], []))
    _update_counts(Application, applications)
    _update_counts(Category, categories)


def _relation_changed(model, related):
    def handler(sender, instance, action, reverse, pk_set, **kwargs):
        if reverse:
            # instance is an Application or Category.
            if action.startswith("post_"):
                instance.update_count()
            return
        if action == "pre_clear":
            instance._cleared_pks = list(getattr(instance, related).values_list("pk", flat=True))
        elif action == "post_clear":
            _update_counts(model, instance.__dict__.pop("_cleared_pks", []))
        elif action in ("post_add", "post_remove"):
            _update_counts(model, pk_set or [])

    return handler


update_application_counts = _relation_changed(Application, "applications")
update_category_counts = _relation_changed(Category, "categories")
m2m_changed.connect(update_application_counts, sender=File.applications.through)
m2m_changed.connect(update_category_counts, sender=File.categories.through)


@receiver(pre_save, sender=System)
def slugify_system_name(sender, **kwargs):
    system = kwargs["instance"]
    if not system.slug and system.name:
        system.slug = slugify(system.name)


@receiver(pre_save, sender=Category)
def slugify_category_name(sender, **kwargs):
    category = kwargs["instance"]
    if not category.slug and category.name:
        category.slug = slugify(category.name)
