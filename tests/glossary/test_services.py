"""The answers of the REST API services @glossary_terms and @tooltip_terms."""

from plone import api
from plone.app.testing import applyProfile
from plone.app.testing import SITE_OWNER_NAME
from plone.app.testing import SITE_OWNER_PASSWORD
from plone.app.textfield.value import RichTextValue
from plone.restapi.testing import RelativeSession

import pytest
import transaction


def html(text):
    return RichTextValue(text, "text/html", "text/x-html-safe")


@pytest.fixture
def glossary(functional):
    """A published glossary on a site that may use the REST API."""
    portal = functional["portal"]
    # Anonymous may only use the REST API with its profile.
    applyProfile(portal, "plone.restapi:default")
    with api.env.adopt_roles(["Manager"]):
        glossary = api.content.create(portal, "Glossary", "glossary")
        api.content.transition(glossary, "publish")
    return glossary


def add_term(glossary, id_, title, definition=None, publish=True):
    with api.env.adopt_roles(["Manager"]):
        term = api.content.create(
            glossary, "Term", id_, title=title, definition=definition
        )
        if publish:
            api.content.transition(term, "publish")
    return term


def get(endpoint, auth=None):
    session = RelativeSession(api.portal.get().absolute_url())
    session.headers.update({"Accept": "application/json"})
    if auth:
        session.auth = auth
    response = session.get(endpoint)
    session.close()
    return response


def glossary_terms(auth=None):
    response = get("glossary/@glossary_terms", auth=auth)
    assert response.status_code == 200
    return response.json()["items"]


def entry(items, title):
    return next(
        item for group in items.values() for item in group if item["title"] == title
    )


def test_glossary_terms_filters_definition(glossary):
    """The definition is the filtered output, not the stored input (#79)."""
    add_term(
        glossary,
        "pecorino",
        "Pecorino",
        html(
            '<p>Cheese<img src="x" onerror="window.probe=1">'
            "<script>window.probe=2</script></p>"
        ),
    )
    transaction.commit()
    definition = entry(glossary_terms(), "Pecorino")["definition"]
    assert "Cheese" in definition
    assert "onerror" not in definition
    assert "<script" not in definition
    assert "window.probe" not in definition


def test_glossary_terms_definition_equals_tooltip_terms(glossary):
    """A resolveuid link differs between input and output."""
    uid = api.content.get_uuid(glossary)
    add_term(
        glossary,
        "pecorino",
        "Pecorino",
        html(
            f'<p>Hard <strong>cheese</strong>, <a href="resolveuid/{uid}">see</a>.</p>'
        ),
    )
    transaction.commit()
    tooltip = get("glossary/@tooltip_terms").json()["items"]
    [tooltip_definition] = next(
        item["definition"] for item in tooltip if item["term"] == "Pecorino"
    )
    definition = entry(glossary_terms(), "Pecorino")["definition"]
    assert definition == tooltip_definition
    assert "resolveuid" not in definition


def test_glossary_terms_without_definition(glossary):
    add_term(glossary, "pecorino", "Pecorino")
    transaction.commit()
    assert entry(glossary_terms(), "Pecorino")["definition"] == ""


def test_glossary_terms_title_without_letters(glossary):
    """A title that normalizes to nothing is grouped under #, not a 500."""
    add_term(glossary, "cheese", "🧀", html("<p>Cheese</p>"))
    add_term(glossary, "pecorino", "Pecorino", html("<p>Sheep cheese</p>"))
    transaction.commit()
    items = glossary_terms()
    assert [item["title"] for item in items["#"]] == ["🧀"]
    assert [item["title"] for item in items["P"]] == ["Pecorino"]


def test_glossary_terms_private_term(glossary):
    """Waking the terms keeps the permission filter of the catalog."""
    add_term(glossary, "draft", "Draft", html("<p>Not yet</p>"), publish=False)
    transaction.commit()
    titles = [item["title"] for group in glossary_terms().values() for item in group]
    assert "Draft" not in titles
    items = glossary_terms(auth=(SITE_OWNER_NAME, SITE_OWNER_PASSWORD))
    assert entry(items, "Draft")["definition"] == "<p>Not yet</p>"


def remove_definition_metadata():
    # Imported here, so that only these tests fail without it.
    from collective.glossary.setuphandlers import remove_definition_metadata

    remove_definition_metadata()


def test_no_definition_metadata(portal):
    """The catalog does not store the unfiltered definition (#79)."""
    assert "definition" not in api.portal.get_tool("portal_catalog").schema()


def test_upgrade_removes_definition_column(portal):
    catalog = api.portal.get_tool("portal_catalog")
    catalog.addColumn("definition")
    setup = api.portal.get_tool("portal_setup")
    setup.setLastVersionForProfile("collective.glossary:default", "7")
    setup.upgradeProfile("collective.glossary:default")
    current = setup.getVersionForProfile("collective.glossary:default")
    assert setup.getLastVersionForProfile("collective.glossary:default") == (current,)
    assert "definition" not in catalog.schema()


def test_upgrade_without_definition_column(portal):
    """A site without the column, or a second run, raises nothing."""
    remove_definition_metadata()
    remove_definition_metadata()
    assert "definition" not in api.portal.get_tool("portal_catalog").schema()


PAYLOAD = (
    '<p>Cheese<img src="x" onerror="window.probe=1"><script>window.probe=2</script></p>'
)


def assert_filtered(definition):
    assert "Cheese" in definition
    assert "onerror" not in definition
    assert "<script" not in definition


def tooltip_definitions(title):
    response = get("glossary/@tooltip_terms")
    assert response.status_code == 200
    return next(i["definition"] for i in response.json()["items"] if i["term"] == title)


def set_definition(term, value):
    term.definition = value
    transaction.commit()


def test_definition_with_unknown_type_does_not_fail(glossary):
    """A content type without a transform must not make the endpoints fail."""
    term = add_term(glossary, "pecorino", "Pecorino")
    set_definition(term, RichTextValue("<p>x</p>", "foo", "text/x-html-safe"))
    assert entry(glossary_terms(), "Pecorino")["definition"] == ""
    assert tooltip_definitions("Pecorino") == [""]


def test_definition_with_html_output_type_is_filtered(glossary):
    """Upgrade step 2 to 3 stored definitions with the output type text/html."""
    term = add_term(glossary, "pecorino", "Pecorino")
    set_definition(term, RichTextValue(PAYLOAD, "text/html", "text/html"))
    assert_filtered(entry(glossary_terms(), "Pecorino")["definition"])
    [definition] = tooltip_definitions("Pecorino")
    assert_filtered(definition)


def test_definition_claiming_safe_input_is_filtered(glossary, monkeypatch):
    """Also where plone.app.textfield lacks the fix for CVE-2026-54503.

    That version returns the input when it claims to be filtered already.
    """
    original = RichTextValue.output_relative_to

    def unpatched(self, context):
        if self.mimeType == self.outputMimeType:
            return self.raw
        return original(self, context)

    monkeypatch.setattr(RichTextValue, "output_relative_to", unpatched)
    term = add_term(glossary, "pecorino", "Pecorino")
    set_definition(term, RichTextValue(PAYLOAD, "text/x-html-safe", "text/x-html-safe"))
    assert_filtered(entry(glossary_terms(), "Pecorino")["definition"])
    [definition] = tooltip_definitions("Pecorino")
    assert_filtered(definition)


def test_glossary_view_title_without_letters(glossary):
    """The glossary view of Blicca groups an emoji title under #."""
    add_term(glossary, "cheese", "🧀", html("<p>Cheese</p>"))
    view = api.content.get_view("view", glossary, glossary.REQUEST)
    assert [item["title"] for item in view.get_entries()["#"]] == ["🧀"]


def test_upgrade_secures_stored_definitions(glossary):
    from collective.glossary.setuphandlers import secure_definitions

    legacy = add_term(glossary, "legacy", "Legacy")
    legacy.definition = RichTextValue(PAYLOAD, "text/html", "text/html")
    claimed = add_term(glossary, "claimed", "Claimed")
    claimed.definition = RichTextValue(PAYLOAD, "text/x-html-safe", "text/x-html-safe")
    secure_definitions()
    for term in (legacy, claimed):
        assert term.definition.raw == PAYLOAD
        assert term.definition.mimeType == "text/html"
        assert term.definition.outputMimeType == "text/x-html-safe"
        assert_filtered(term.definition.output)


def test_upgrade_through_portal_setup_secures_definitions(glossary):
    term = add_term(glossary, "legacy", "Legacy")
    term.definition = RichTextValue(PAYLOAD, "text/html", "text/html")
    setup = api.portal.get_tool("portal_setup")
    setup.setLastVersionForProfile("collective.glossary:default", "7")
    setup.upgradeProfile("collective.glossary:default")
    assert term.definition.outputMimeType == "text/x-html-safe"
    assert_filtered(term.definition.output)


def test_upgrade_from_8_removes_definition_column(portal):
    """Version 3.2.1 is at profile version 8 and keeps the column."""
    catalog = api.portal.get_tool("portal_catalog")
    catalog.addColumn("definition")
    setup = api.portal.get_tool("portal_setup")
    setup.setLastVersionForProfile("collective.glossary:default", "8")
    setup.upgradeProfile("collective.glossary:default")
    assert "definition" not in catalog.schema()
