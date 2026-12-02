from plone import api
from plone.registry import FieldRef
from plone.registry import Record
from Products.CMFPlone.interfaces import INonInstallable
from zope.interface import implementer


CACHING_PROFILE = "profile-collective.glossary:caching"
OPERATION_MAPPING = "plone.caching.interfaces.ICacheSettings.operationMapping"
PURGED_TYPES = "plone.app.caching.interfaces.IPloneCacheSettings.purgedContentTypes"
OPERATION = "plone.app.caching.terseCaching"
RULESET = "collective.glossary.terms"
# The same values as in profiles/caching/registry.xml.
RULESET_OPTIONS = {"anonOnly": True, "vary": "Accept, Authorization"}


@implementer(INonInstallable)
class HiddenProfiles:  # pragma: no cover
    @staticmethod
    def getNonInstallableProfiles():
        """Do not show on Plone's list of installable profiles."""
        return [
            "collective.glossary:caching",
            "collective.glossary:uninstall",
        ]


def setup_caching(context=None):
    """Apply the caching profile when plone.app.caching is installed.

    Without plone.app.caching the caching rules have nothing to configure,
    and the profile cannot be applied.
    """
    registry = api.portal.get_tool("portal_registry")
    if OPERATION_MAPPING not in registry.records:
        return
    setup = api.portal.get_tool("portal_setup")
    setup.runAllImportStepsFromProfile(CACHING_PROFILE, dependency_strategy="ignore")


def upgrade_caching_7(context=None):
    """Keep answers for logged-in users private and purge changed terms.

    Adds only what the caching profile gained in version 7, so the operation,
    the maximum ages, and options an administrator set stay as they are.
    """
    registry = api.portal.get_tool("portal_registry")
    if OPERATION_MAPPING not in registry.records:
        return
    for option, value in RULESET_OPTIONS.items():
        name = f"{OPERATION}.{RULESET}.{option}"
        if name in registry.records:
            continue
        ref = f"{OPERATION}.{option}"
        field = FieldRef(ref, registry.records[ref].field)
        registry.records[name] = Record(field, value)
    purged_types = registry[PURGED_TYPES]
    if "Term" not in purged_types:
        registry[PURGED_TYPES] = (*purged_types, "Term")


def post_install(context):
    """Post install script."""
    setup_caching()
