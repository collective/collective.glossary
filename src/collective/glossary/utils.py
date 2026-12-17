from collective.glossary.logger import logger
from plone.app.textfield.interfaces import TransformError
from plone.app.textfield.value import RichTextValue
from plone.i18n.normalizer.base import baseNormalize
from zope.globalrequest import getRequest


HTML = "text/html"
SAFE_HTML = "text/x-html-safe"
# The group of a term whose title normalizes to nothing, for example an emoji.
GROUP_WITHOUT_LETTER = "#"


def get_request_information():
    try:
        request = getRequest()
        user = request["AUTHENTICATED_USER"]
        ip = request["REMOTE_ADDR"]
        return user, ip
    except KeyError:
        return "test", "127.0.0.1"  # running tests


def safe_richtext(value):
    """Return the rich text value with Plone's safe HTML filter as output.

    An input type that claims to be filtered already counts as HTML, and an
    output type other than safe HTML becomes safe HTML. Upgrade step 2 to 3
    stored definitions with the output type text/html, which plone.app.textfield
    returns unfiltered, as it returns a claimed safe input before the fix for
    CVE-2026-54503. Returns the value itself when it needs no change.
    """
    mime_type = value.mimeType or HTML
    if mime_type == SAFE_HTML:
        mime_type = HTML
    if mime_type == value.mimeType and value.outputMimeType == SAFE_HTML:
        return value
    return RichTextValue(value.raw, mime_type, SAFE_HTML, value.encoding)


def filtered_definition(term):
    """Return the definition of a term after Plone's safe HTML filter.

    Never the stored input: frontends and views insert the definition as HTML.
    A definition that cannot be transformed counts as empty.
    """
    value = term.definition
    if not value or value.raw is None:
        return ""
    try:
        return safe_richtext(value).output or ""
    except TransformError:
        logger.warning(
            "Cannot filter the definition of %s, shown as empty.",
            "/".join(term.getPhysicalPath()),
            exc_info=True,
        )
        return ""


def glossary_letter(title):
    """Return the group of a term: the first letter of its normalized title."""
    return baseNormalize(title).upper()[:1] or GROUP_WITHOUT_LETTER
