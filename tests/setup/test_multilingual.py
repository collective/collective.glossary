"""Glossary and Term are translatable when plone.app.multilingual is installed."""

from plone import api
from plone.app.testing import applyProfile


TYPES = ("Glossary", "Term")
TRANSLATABLE = "plone.translatable"


def behaviors(type_id):
    return api.portal.get_tool("portal_types")[type_id].behaviors


def enable_translatable_types():
    # Imported here, so that only the tests that call it fail without it.
    from collective.glossary.setuphandlers import enable_translatable_types

    enable_translatable_types()


def multilingual_installed_first(portal):
    """plone.app.multilingual installed before collective.glossary.

    plone.app.multilingual adds the behavior only to the types that exist
    when it is installed, so the glossary types are left without it.
    """
    applyProfile(portal, "plone.app.multilingual:default")
    for type_id in TYPES:
        fti = api.portal.get_tool("portal_types")[type_id]
        fti._updateProperty(
            "behaviors", tuple(b for b in fti.behaviors if b != TRANSLATABLE)
        )


def test_not_translatable_without_multilingual(portal):
    for type_id in TYPES:
        assert TRANSLATABLE not in behaviors(type_id)


def test_multilingual_installed_later(portal):
    """plone.app.multilingual adds the behavior to types that exist already."""
    applyProfile(portal, "plone.app.multilingual:default")
    for type_id in TYPES:
        assert TRANSLATABLE in behaviors(type_id)


def test_install_after_multilingual(portal):
    multilingual_installed_first(portal)
    applyProfile(portal, "collective.glossary:default")
    for type_id in TYPES:
        assert TRANSLATABLE in behaviors(type_id)


def test_upgrade_after_multilingual(portal):
    multilingual_installed_first(portal)
    setup = api.portal.get_tool("portal_setup")
    setup.setLastVersionForProfile("collective.glossary:default", "9")
    setup.upgradeProfile("collective.glossary:default")
    current = setup.getVersionForProfile("collective.glossary:default")
    assert setup.getLastVersionForProfile("collective.glossary:default") == (current,)
    for type_id in TYPES:
        assert TRANSLATABLE in behaviors(type_id)


def test_enable_without_multilingual(portal):
    """Without plone.app.multilingual the behavior is not added."""
    enable_translatable_types()
    for type_id in TYPES:
        assert TRANSLATABLE not in behaviors(type_id)


def test_enable_twice(portal):
    multilingual_installed_first(portal)
    enable_translatable_types()
    enable_translatable_types()
    for type_id in TYPES:
        assert behaviors(type_id).count(TRANSLATABLE) == 1
