from django.db import models
from django.db.models.signals import post_save, pre_save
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
    name = models.CharField(max_length=132, blank=True, null=True)
    email = models.CharField(max_length=132, blank=True, null=True, unique=True)

    def __str__(self) -> str:
        return self.name or self.email or ""


class System(models.Model):
    name = models.CharField(max_length=32, blank=True, null=True, unique=True)
    slug = models.SlugField(max_length=32, blank=True, null=True, unique=True)
    icon = models.CharField(max_length=32, choices=ICONS, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    count = models.IntegerField(default=0)

    def __str__(self) -> str:
        return self.name or ""

    def update_count(self):
        self.count = len(self.files.all())
        self.save()


class Application(models.Model):
    name = models.CharField(max_length=32, blank=True, null=True, unique=True)
    version = models.CharField(max_length=32, blank=True, null=True)
    icon = models.CharField(max_length=32, choices=ICONS, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    count = models.IntegerField(default=0)

    def __str__(self) -> str:
        return ":".join(part for part in (self.name, self.version) if part)

    def update_count(self):
        self.count = len(self.files.all())
        self.save()


class Category(models.Model):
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

    def update_count(self):
        self.count = len(self.files.all())
        self.save()


class File(models.Model):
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


@receiver(post_save, sender=File)
def update_system_count(sender, **kwargs):
    file = kwargs["instance"]
    if file.system is not None:
        file.system.update_count()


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
