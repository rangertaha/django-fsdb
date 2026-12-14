"""Tests for fsdb models, signals, and Meta options."""

import pytest
from django.db import IntegrityError

from fsdb.models import Application, Category, File, Subscriber, System

pytestmark = pytest.mark.django_db


def make_system(name="Linux", **kwargs):
    return System.objects.create(name=name, **kwargs)


def make_file(system, path="etc/hosts", **kwargs):
    kwargs.setdefault("name", path.rsplit("/", 1)[-1])
    return File.objects.create(system=system, path=path, **kwargs)


class TestSubscriber:
    def test_str_returns_name(self):
        subscriber = Subscriber.objects.create(name="Alice", email="alice@example.com")
        assert str(subscriber) == "Alice"

    def test_str_without_name_falls_back_to_email(self):
        assert str(Subscriber.objects.create(email="alice@example.com")) == "alice@example.com"
        assert str(Subscriber()) == ""

    def test_email_is_unique(self):
        Subscriber.objects.create(name="Alice", email="alice@example.com")
        with pytest.raises(IntegrityError):
            Subscriber.objects.create(name="Alicia", email="alice@example.com")


class TestSystem:
    def test_str_returns_name(self):
        assert str(make_system("Linux")) == "Linux"

    def test_slug_is_generated_from_name_on_save(self):
        system = make_system("Arch Linux")
        assert system.slug == "arch-linux"

    def test_explicit_slug_is_preserved(self):
        system = make_system("Arch Linux", slug="btw")
        assert system.slug == "btw"

    def test_several_systems_without_names(self):
        first = System.objects.create()
        second = System.objects.create()
        assert first.slug is None and second.slug is None
        assert str(first) == ""

    def test_update_count_stores_number_of_files(self):
        system = make_system()
        make_file(system, "etc/hosts")
        make_file(system, "etc/passwd")
        system.update_count()
        system.refresh_from_db()
        assert system.count == 2

    def test_name_is_unique(self):
        make_system("Linux")
        with pytest.raises(IntegrityError):
            make_system("Linux")


class TestApplication:
    def test_str_combines_name_and_version(self):
        app = Application.objects.create(name="firefox", version="1.0")
        assert str(app) == "firefox:1.0"

    def test_str_skips_missing_version_and_name(self):
        assert str(Application(name="firefox")) == "firefox"
        assert str(Application()) == ""

    def test_update_count_stores_number_of_files(self):
        system = make_system()
        app = Application.objects.create(name="firefox")
        file = make_file(system)
        file.applications.add(app)
        app.update_count()
        app.refresh_from_db()
        assert app.count == 1


class TestCategory:
    def test_str_returns_name(self):
        category = Category.objects.create(name="Logs")
        assert str(category) == "Logs"

    def test_slug_is_generated_from_name_on_save(self):
        category = Category.objects.create(name="Web Browsers")
        assert category.slug == "web-browsers"

    def test_explicit_slug_is_preserved(self):
        category = Category.objects.create(name="Web Browsers", slug="www")
        assert category.slug == "www"

    def test_several_categories_without_names(self):
        first = Category.objects.create()
        second = Category.objects.create()
        assert first.slug is None and second.slug is None
        assert str(first) == ""

    def test_update_count_stores_number_of_files(self):
        system = make_system()
        category = Category.objects.create(name="Logs")
        file = make_file(system, "var/log/syslog")
        file.categories.add(category)
        category.update_count()
        category.refresh_from_db()
        assert category.count == 1

    def test_ordered_by_rank_descending(self):
        Category.objects.create(name="low", rank=1)
        Category.objects.create(name="high", rank=9)
        Category.objects.create(name="mid", rank=5)
        assert list(Category.objects.values_list("name", flat=True)) == ["high", "mid", "low"]

    def test_verbose_name_plural(self):
        assert str(Category._meta.verbose_name_plural) == "Categories"


class TestFile:
    def test_str_returns_path(self):
        system = make_system()
        assert str(make_file(system, "etc/hosts")) == "etc/hosts"

    def test_str_without_path_falls_back_to_name(self):
        assert str(File(name="hosts")) == "hosts"
        assert str(File()) == ""

    def test_ordered_by_rank_descending(self):
        system = make_system()
        make_file(system, "low", rank=1)
        make_file(system, "high", rank=9)
        make_file(system, "mid", rank=5)
        assert list(File.objects.values_list("path", flat=True)) == ["high", "mid", "low"]

    def test_inactive_by_default(self):
        system = make_system()
        assert make_file(system).active is False

    def test_saving_a_file_refreshes_the_system_count(self):
        system = make_system()
        make_file(system, "etc/hosts")
        system.refresh_from_db()
        assert system.count == 1
        make_file(system, "etc/passwd")
        system.refresh_from_db()
        assert system.count == 2

    def test_saves_without_a_system(self):
        file = File.objects.create(path="etc/hosts", name="hosts")
        assert file.system is None

    def test_timestamps_are_set_on_create(self):
        system = make_system()
        file = make_file(system)
        assert file.created is not None
        assert file.updated is not None

    def test_created_is_stable_and_updated_advances_on_save(self):
        system = make_system()
        file = make_file(system)
        created, updated = file.created, file.updated
        file.description = "changed"
        file.save()
        file.refresh_from_db()
        assert file.created == created
        assert file.updated > updated


class TestCachedCounts:
    def counts(self, *objs):
        for obj in objs:
            obj.refresh_from_db()
        return [obj.count for obj in objs]

    def test_moving_a_file_updates_both_systems(self):
        linux, bsd = make_system("Linux"), make_system("OpenBSD")
        file = make_file(linux)
        assert self.counts(linux, bsd) == [1, 0]
        file.system = bsd
        file.save()
        assert self.counts(linux, bsd) == [0, 1]
        file.system = None
        file.save()
        assert self.counts(linux, bsd) == [0, 0]

    def test_deleting_a_file_updates_all_counts(self):
        system = make_system()
        app = Application.objects.create(name="firefox")
        category = Category.objects.create(name="Config")
        file = make_file(system)
        file.applications.add(app)
        file.categories.add(category)
        make_file(system, "etc/passwd").applications.add(app)
        assert self.counts(system, app, category) == [2, 2, 1]
        file.delete()
        assert self.counts(system, app, category) == [1, 1, 0]

    def test_deleting_a_system_with_files(self):
        system = make_system()
        app = Application.objects.create(name="firefox")
        make_file(system).applications.add(app)
        system.delete()
        assert self.counts(app) == [0]
        assert not File.objects.exists()

    def test_adding_and_removing_applications(self):
        file = make_file(make_system())
        firefox = Application.objects.create(name="firefox")
        chrome = Application.objects.create(name="chrome")
        file.applications.add(firefox, chrome)
        assert self.counts(firefox, chrome) == [1, 1]
        file.applications.remove(chrome)
        assert self.counts(firefox, chrome) == [1, 0]
        file.applications.clear()
        assert self.counts(firefox, chrome) == [0, 0]

    def test_adding_and_removing_categories(self):
        file = make_file(make_system())
        logs = Category.objects.create(name="Logs")
        file.categories.set([logs])
        assert self.counts(logs) == [1]
        file.categories.clear()
        assert self.counts(logs) == [0]

    def test_reverse_side_updates_counts(self):
        system = make_system()
        app = Application.objects.create(name="firefox")
        category = Category.objects.create(name="Logs")
        hosts, passwd = make_file(system, "etc/hosts"), make_file(system, "etc/passwd")
        app.files.add(hosts, passwd)
        category.files.add(hosts)
        assert self.counts(app, category) == [2, 1]
        app.files.remove(passwd)
        category.files.clear()
        assert self.counts(app, category) == [1, 0]

    def test_saving_a_stale_object_keeps_the_count(self):
        system = make_system()
        app = Application.objects.create(name="firefox")
        category = Category.objects.create(name="Logs")
        file = make_file(system)
        file.applications.add(app)
        file.categories.add(category)
        for obj in (system, app, category):
            obj.description = "changed"
            obj.save()
        system, app, category = (
            type(obj).objects.get(pk=obj.pk) for obj in (system, app, category)
        )
        assert [system.count, app.count, category.count] == [1, 1, 1]
        assert system.description == "changed"

    def test_resaving_a_file_without_moving_it_skips_the_recount(self, django_assert_num_queries):
        file = make_file(make_system())
        file.description = "changed"
        # pre-save lookup of the old system, then the UPDATE
        with django_assert_num_queries(2):
            file.save()
