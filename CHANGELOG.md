# Changelog

<!--
   You should *NOT* be adding new change log entries to this file.
   You should create a file in the news directory instead.
   For helpful instructions, please see:
   https://github.com/plone/plone.releaser/blob/master/ADD-A-NEWS-ITEM.rst
-->

<!-- towncrier release notes start -->

## 3.2.0 (2026-12-03)


### New features:

- When plone.app.caching purges a caching proxy, changing, publishing, retracting, or deleting a term purges the answers of `@tooltip_terms` and `@glossary_terms` of its glossary and of every folder above it, also on Plone 6.0.
  Moving or renaming a term, its glossary, or a folder above it purges these answers at the old and at the new place.
  Installing or upgrading adds *Term* to the content types to purge.
  @jensens [#82](https://github.com/collective/collective.glossary/issues/82)


### Bug fixes:

- With plone.app.caching, answers of `@tooltip_terms` and `@glossary_terms` to logged-in users are no longer marked public: they may contain unpublished terms and get `max-age=0, must-revalidate, private`.
  Answers to anonymous visitors vary on `Accept`, `Authorization`, and `Origin`.
  The upgrade step sets both options for the operation the *Glossary terms* ruleset is mapped to, also where saving the ruleset form stored the defaults, and keeps the operation, the maximum ages, and a *Vary* an administrator entered.
  @jensens [#82](https://github.com/collective/collective.glossary/issues/82)

## 3.1.0 (2026-11-02)


### New features:

- Cache the `@tooltip_terms` and `@glossary_terms` services with plone.app.caching: they use the new *Glossary terms* ruleset, which installing or upgrading maps to terse caching with `s-maxage=300` when plone.app.caching is installed.
  Volto fetches `@tooltip_terms` on every page view; a caching proxy now keeps it for 5 minutes.
  @jladage [#77](https://github.com/collective/collective.glossary/issues/77)

## 3.0.2 (2026-10-13)


### Bug fixes:

- Add `IGlossaryLayer` as copy of `IBrowserLayer`.
  This is needed for backwards compatibility with sites that started on version 2 or earlier.
  @mauritsvanrees [#75](https://github.com/collective/collective.glossary/issues/75)

## 3.0.1 (2025-06-27)


### New features:

- Service "@tooltip_terms" returns terms in context. This supports multilingual sites. @ksuess [#1017](https://github.com/collective/collective.glossary/issues/1017)

## 3.0.0 (2025-06-27)

No significant changes.


## 3.0.0a0 (2025-06-27)


### Internal:

- Add-on structure of Cookieplone backend add-on. @ksuess [#72](https://github.com/collective/collective.glossary/issues/72)

## 2.1.2a0

