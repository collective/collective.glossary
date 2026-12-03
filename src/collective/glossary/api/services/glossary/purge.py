from Acquisition import aq_inner
from Acquisition import aq_parent
from collective.glossary.interfaces import ITerm
from OFS.interfaces import IObjectWillBeAddedEvent
from OFS.interfaces import IObjectWillBeMovedEvent
from plone.app.caching.utils import isPurged
from Products.CMFCore.interfaces import IActionSucceededEvent
from Products.CMFCore.interfaces import ISiteRoot
from z3c.caching.interfaces import IPurgePaths
from z3c.caching.purge import Purge
from zope.component import adapter
from zope.event import notify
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


@adapter(ITerm, IActionSucceededEvent)
def purge_on_workflow_transition(term, event):
    """Purge after a transition, which may hide or show the term.

    plone.app.caching does so itself only from version 4.1 on (Plone 6.1).
    """
    if isPurged(term):
        notify(Purge(term))


@adapter(ITerm, IObjectWillBeMovedEvent)
def purge_before_move(term, event):
    """Purge the old location before a term is moved, renamed, or deleted.

    Also when its glossary or a folder above it is.  The purge paths are
    computed now, so they are those of the old location.  plone.app.caching
    purges only the new location after a move, and purges after a deletion
    only from version 4.1 on (Plone 6.1).
    """
    if IObjectWillBeAddedEvent.providedBy(event):
        return
    if isPurged(term):
        notify(Purge(term))
