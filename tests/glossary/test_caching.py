from collective.glossary.api.services.glossary.get import GetGlossaryTerms
from collective.glossary.api.services.glossary.get import GetTooltipTerms
from collective.glossary.setuphandlers import OPERATION_MAPPING
from collective.glossary.setuphandlers import setup_caching
from plone import api
from plone.app.testing import applyProfile
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD
from plone.registry import FieldRef
from plone.registry import Record
from plone.restapi.testing import RelativeSession
from z3c.caching.interfaces import IPurgePaths
from z3c.caching.registry import lookup
from zope.component import getAdapter
from zope.component import getAdapters

import pytest
import transaction


RULESET = "plone.app.caching.terseCaching.collective.glossary.terms"
MAXAGE = f"{RULESET}.maxage"
SMAXAGE = f"{RULESET}.smaxage"
ANON_ONLY = f"{RULESET}.anonOnly"
VARY = f"{RULESET}.vary"
PURGED_TYPES = "plone.app.caching.interfaces.IPloneCacheSettings.purgedContentTypes"


def install_caching(portal):
    """Install plone.app.caching with a caching proxy, then our rules."""
    applyProfile(portal, "plone.app.caching:default")
    applyProfile(portal, "plone.app.caching:with-caching-proxy")
    setup_caching()
    api.portal.set_registry_record(
        "plone.caching.interfaces.ICacheSettings.enabled", True
    )


@pytest.mark.parametrize("service", [GetGlossaryTerms, GetTooltipTerms])
def test_ruleset(integration, service):
    assert lookup(service()) == "collective.glossary.terms"


def test_setup_caching_without_plone_app_caching(portal):
    """Without plone.app.caching there is nothing to configure."""
    registry = api.portal.get_tool("portal_registry")
    assert OPERATION_MAPPING not in registry.records
    setup_caching()
    assert SMAXAGE not in registry.records


def test_setup_caching(portal):
    install_caching(portal)
    mapping = api.portal.get_registry_record(OPERATION_MAPPING)
    assert mapping["collective.glossary.terms"] == "plone.app.caching.terseCaching"
    # The rulesets of plone.app.caching itself are kept.
    assert mapping["plone.content.dynamic"] == "plone.app.caching.terseCaching"
    assert api.portal.get_registry_record(SMAXAGE) == 300
    # Answers to logged-in users stay private and anonymous ones vary.
    assert api.portal.get_registry_record(ANON_ONLY) is True
    assert api.portal.get_registry_record(VARY) == "Accept, Authorization"
    purged_types = api.portal.get_registry_record(PURGED_TYPES)
    assert "Term" in purged_types
    # The purged types of plone.app.caching itself are kept.
    assert {"File", "Image", "News Item"} <= set(purged_types)


def test_setup_caching_twice(portal):
    install_caching(portal)
    setup_caching()
    assert api.portal.get_registry_record(PURGED_TYPES).count("Term") == 1


def test_term_is_purged(portal):
    from plone.app.caching.utils import isPurged

    install_caching(portal)
    term = create_term(portal)
    assert isPurged(term)
    assert "collective.glossary" in [
        name for name, _ in getAdapters((term,), IPurgePaths)
    ]


def simulate_3_1_0(portal):
    """Caching as collective.glossary 3.1.0 set it up."""
    install_caching(portal)
    registry = api.portal.get_tool("portal_registry")
    for name in (ANON_ONLY, VARY):
        del registry.records[name]
    registry[PURGED_TYPES] = tuple(
        name for name in registry[PURGED_TYPES] if name != "Term"
    )
    return registry


def run_upgrade():
    # Imported here, so that only the upgrade tests fail without it.
    from collective.glossary.setuphandlers import upgrade_caching_7

    upgrade_caching_7()


def caching_settings(registry):
    return {name: registry[name] for name in (ANON_ONLY, VARY, PURGED_TYPES)}


def test_upgrade_adds_settings(portal):
    registry = simulate_3_1_0(portal)
    run_upgrade()
    assert registry[ANON_ONLY] is True
    assert registry[VARY] == "Accept, Authorization"
    assert registry[PURGED_TYPES].count("Term") == 1
    # The upgrade and the caching profile agree.
    upgraded = caching_settings(registry)
    setup_caching()
    assert caching_settings(registry) == upgraded


def test_upgrade_keeps_settings(portal):
    """Settings an administrator changed survive the upgrade."""
    registry = simulate_3_1_0(portal)
    registry[MAXAGE] = 5
    registry[SMAXAGE] = 120
    mapping = dict(registry[OPERATION_MAPPING])
    mapping["collective.glossary.terms"] = "plone.app.caching.moderateCaching"
    registry[OPERATION_MAPPING] = mapping
    global_vary = "plone.app.caching.terseCaching.vary"
    registry.records[VARY] = Record(
        FieldRef(global_vary, registry.records[global_vary].field), "Accept"
    )
    run_upgrade()
    assert registry[MAXAGE] == 5
    assert registry[SMAXAGE] == 120
    assert registry[OPERATION_MAPPING]["collective.glossary.terms"] == (
        "plone.app.caching.moderateCaching"
    )
    assert registry[VARY] == "Accept"
    assert registry[ANON_ONLY] is True


def test_upgrade_through_portal_setup(portal):
    """Upgrading the profile from version 6 runs the step."""
    registry = simulate_3_1_0(portal)
    setup = api.portal.get_tool("portal_setup")
    setup.setLastVersionForProfile("collective.glossary:default", "6")
    setup.upgradeProfile("collective.glossary:default")
    assert setup.getLastVersionForProfile("collective.glossary:default") == ("7",)
    assert registry[ANON_ONLY] is True


def test_upgrade_without_plone_app_caching(portal):
    """Without plone.app.caching there is nothing to upgrade."""
    run_upgrade()
    registry = api.portal.get_tool("portal_registry")
    assert ANON_ONLY not in registry.records
    assert PURGED_TYPES not in registry.records


@pytest.fixture
def caching_site(functional):
    # Anonymous may only use the REST API with its profile.
    applyProfile(functional["portal"], "plone.restapi:default")
    install_caching(functional["portal"])
    transaction.commit()
    return functional["portal"].absolute_url()


@pytest.fixture
def anon_session(caching_site):
    session = RelativeSession(caching_site)
    session.headers.update({"Accept": "application/json"})
    yield session
    session.close()


@pytest.fixture
def auth_session(caching_site):
    session = RelativeSession(caching_site)
    session.headers.update({"Accept": "application/json"})
    session.auth = (SITE_OWNER_NAME, SITE_OWNER_PASSWORD)
    yield session
    session.close()


ENDPOINTS = ["@tooltip_terms", "@glossary_terms"]


@pytest.mark.parametrize("endpoint", ENDPOINTS)
def test_anonymous_cache_control(anon_session, endpoint):
    response = anon_session.get(endpoint)
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == (
        "max-age=10, s-maxage=300, proxy-revalidate, public"
    )
    vary = {value.strip() for value in response.headers["Vary"].split(",")}
    assert {"Accept", "Authorization"} <= vary


@pytest.mark.parametrize("endpoint", ENDPOINTS)
def test_authenticated_cache_control(auth_session, endpoint):
    """An answer for a logged-in user may contain unpublished terms."""
    response = auth_session.get(endpoint)
    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "max-age=0, must-revalidate, private"


def create_term(container):
    """Create a glossary in the container and a term in the glossary."""
    with api.env.adopt_roles(["Manager"]):
        glossary = api.content.create(container, "Glossary", "glossary")
        return api.content.create(glossary, "Term", "term", title="Term")


def create_folder(portal):
    with api.env.adopt_roles(["Manager"]):
        return api.content.create(portal, "Folder", "en")


def purge_paths(term):
    adapter = getAdapter(term, IPurgePaths, name="collective.glossary")
    assert adapter.getAbsolutePaths() == []
    return sorted(adapter.getRelativePaths())


def expected_paths(*bases):
    return sorted(
        f"{prefix}{base}/{endpoint}"
        for base in bases
        for endpoint in ("@tooltip_terms", "@glossary_terms")
        for prefix in ("", "/++api++")
    )


def test_purge_paths(portal):
    """Every container from the glossary up to the site answers with the term."""
    term = create_term(create_folder(portal))
    assert purge_paths(term) == expected_paths(
        "/plone/en/glossary", "/plone/en", "/plone"
    )


def test_purge_paths_glossary_in_site_root(portal):
    term = create_term(portal)
    assert purge_paths(term) == expected_paths("/plone/glossary", "/plone")


def test_purge_paths_virtual_root(portal):
    """With the site as virtual root, its own paths start with the endpoint."""
    term = create_term(create_folder(portal))
    portal.REQUEST.other["VirtualRootPhysicalPath"] = portal.getPhysicalPath()
    paths = purge_paths(term)
    assert paths == expected_paths("/en/glossary", "/en", "")
    assert not any("//" in path for path in paths)
