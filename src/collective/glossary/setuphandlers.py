from plone import api
from plone.caching.interfaces import ICachingOperationType
from plone.registry import FieldRef
from plone.registry import Record
from Products.CMFPlone.interfaces import INonInstallable
from zope.component import queryUtility
from zope.interface import implementer


CACHING_PROFILE = "profile-collective.glossary:caching"
OPERATION_MAPPING = "plone.caching.interfaces.ICacheSettings.operationMapping"
PURGED_TYPES = "plone.app.caching.interfaces.IPloneCacheSettings.purgedContentTypes"
OPERATION = "plone.app.caching.terseCaching"
RULESET = "collective.glossary.terms"
# The same values as in profiles/caching/registry.xml.
RULESET_OPTIONS = {"anonOnly": True, "vary": "Accept, Authorization, Origin"}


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

    Sets the options of the operation the ruleset is mapped to, terse caching
    when it is not mapped.  Up to version 6, a false ``anonOnly`` or an empty
    ``vary`` can only be the default, also when saving the ruleset form stored
    it, so both are set.  A ``vary`` an administrator entered is kept, and so
    are the operation and the maximum ages.
    """
    registry = api.portal.get_tool("portal_registry")
    if OPERATION_MAPPING not in registry.records:
        return
    mapping = registry[OPERATION_MAPPING] or {}
    operation = queryUtility(
        ICachingOperationType, name=mapping.get(RULESET, OPERATION)
    )
    options = getattr(operation, "options", ())
    for option, value in RULESET_OPTIONS.items():
        ref = f"{operation.prefix}.{option}" if option in options else None
        if ref not in registry.records:
            # The operation has no such option, as "no caching".
            continue
        name = f"{operation.prefix}.{RULESET}.{option}"
        if name not in registry.records:
            field = FieldRef(ref, registry.records[ref].field)
            registry.records[name] = Record(field, value)
        elif not registry[name]:
            registry[name] = value
    purged_types = registry[PURGED_TYPES]
    if "Term" not in purged_types:
        registry[PURGED_TYPES] = (*purged_types, "Term")


def post_install(context):
    """Post install script."""
    setup_caching()
