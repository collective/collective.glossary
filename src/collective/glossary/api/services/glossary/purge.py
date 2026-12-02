from Acquisition import aq_inner
from Acquisition import aq_parent
from collective.glossary.interfaces import ITerm
from Products.CMFCore.interfaces import ISiteRoot
from z3c.caching.interfaces import IPurgePaths
from zope.component import adapter
from zope.interface import implementer


ENDPOINTS = ("@tooltip_terms", "@glossary_terms")
TRAVERSAL_PREFIX = "/++api++"


@implementer(IPurgePaths)
@adapter(ITerm)
class TermsPurgePaths:
    """Paths of the term endpoints whose answers contain a term.

    Both endpoints search the whole subtree of their context, so the answer
    of every container from the glossary up to the site contains the term.
    """

    def __init__(self, context):
        self.context = context

    def getRelativePaths(self):
        paths = []
        container = aq_parent(aq_inner(self.context))
        while container is not None:
            base = f"/{container.virtual_url_path()}".rstrip("/")
            for endpoint in ENDPOINTS:
                paths.append(f"{base}/{endpoint}")
                paths.append(f"{TRAVERSAL_PREFIX}{base}/{endpoint}")
            if ISiteRoot.providedBy(container):
                break
            container = aq_parent(container)
        return paths

    def getAbsolutePaths(self):
        return []
