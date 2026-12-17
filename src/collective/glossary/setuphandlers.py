from collective.glossary.logger import logger
from collective.glossary.utils import safe_richtext
from plone import api
from plone.caching.interfaces import ICachingOperationType
from plone.registry import FieldRef
from plone.registry import Record
from Products.CMFPlone.interfaces import INonInstallable
from Products.CMFPlone.utils import get_installer
from zope.component import queryUtility
from zope.interface import implementer


CACHING_PROFILE = "profile-collective.glossary:caching"
OPERATION_MAPPING = "plone.caching.interfaces.ICacheSettings.operationMapping"
PURGED_TYPES = "plone.app.caching.interfaces.IPloneCacheSettings.purgedContentTypes"
# The operation of the ruleset when it is not mapped, as in the caching profile.
DEFAULT_OPERATION = "plone.app.caching.terseCaching"
RULESET = "collective.glossary.terms"
# The same values as in profiles/caching/registry.xml.
RULESET_OPTIONS = {"anonOnly": True, "vary": "Accept, Authorization, Origin"}
TRANSLATABLE = "plone.translatable"
TRANSLATABLE_TYPES = ("Glossary", "Term")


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
    name = mapping.get(RULESET, DEFAULT_OPERATION)
    operation = queryUtility(ICachingOperationType, name=name)
    if operation is not None:
        # None: the ruleset is mapped to an operation of a removed add-on.
        _set_ruleset_options(registry, operation)
    _add_term_to_purged_types(registry)


def _set_ruleset_options(registry, operation):
    for option, value in RULESET_OPTIONS.items():
        if option not in getattr(operation, "options", ()):
            # The operation has no such option, as "no caching".
            continue
        ref = f"{operation.prefix}.{option}"
        if ref not in registry.records:
            # No global record of the option to refer to.
            continue
        name = f"{operation.prefix}.{RULESET}.{option}"
        if name not in registry.records:
            field = FieldRef(ref, registry.records[ref].field)
            registry.records[name] = Record(field, value)
        elif not registry[name]:
            registry[name] = value


def _add_term_to_purged_types(registry):
    if PURGED_TYPES not in registry.records:
        # plone.caching without plone.app.caching: nothing is purged.
        return
    purged_types = registry[PURGED_TYPES] or ()
    if "Term" not in purged_types:
        registry[PURGED_TYPES] = (*purged_types, "Term")


def remove_definition_metadata(context=None):
    """Remove the catalog metadata "definition".

    It held the definition as entered, without Plone's safe HTML filter,
    and @glossary_terms returned it (#79). Nothing reads it anymore.
    """
    catalog = api.portal.get_tool("portal_catalog")
    if "definition" in catalog.schema():
        catalog.delColumn("definition")


def secure_definitions(context=None):
    """Store every definition with Plone's safe HTML filter as output.

    Upgrade step 2 to 3 stored definitions with the output type text/html,
    which every view, endpoint, and the REST API serialization of a term
    return unfiltered (#79). The input stays as it is.
    """
    catalog = api.portal.get_tool("portal_catalog")
    changed = 0
    for brain in catalog.unrestrictedSearchResults(portal_type="Term"):
        term = brain._unrestrictedGetObject()
        value = term.definition
        if not value or value.raw is None:
            continue
        safe = safe_richtext(value)
        if safe is not value:
            term.definition = safe
            changed += 1
    logger.info("Set the safe HTML output type on %s term definitions.", changed)


def enable_translatable_types(context=None):
    """Make Glossary and Term translatable when plone.app.multilingual is installed.

    plone.app.multilingual adds the behavior plone.translatable only to the
    types that exist when it is installed. When it was installed first, the
    glossary types stay without it, and glossaries of different languages
    cannot be linked as translations.
    """
    portal = api.portal.get()
    if not get_installer(portal).is_product_installed("plone.app.multilingual"):
        return
    types = api.portal.get_tool("portal_types")
    for type_id in TRANSLATABLE_TYPES:
        fti = types.get(type_id)
        if fti is None or TRANSLATABLE in fti.behaviors:
            continue
        fti._updateProperty("behaviors", (*fti.behaviors, TRANSLATABLE))


def post_install(context):
    """Post install script."""
    setup_caching()
    enable_translatable_types()
