# collective.glossary

[![PyPI version](https://badge.fury.io/py/collective.glossary.svg)](https://badge.fury.io/py/collective.glossary)
[![Python versions](https://img.shields.io/pypi/pyversions/collective.glossary.svg)](https://pypi.org/project/collective.glossary/)
[![Plone versions](https://img.shields.io/badge/Plone-6.0%20|%206.1%20|%206.2-blue.svg)](https://plone.org)
[![CI](https://github.com/collective/collective.glossary/actions/workflows/ci.yml/badge.svg)](https://github.com/collective/collective.glossary/actions/workflows/ci.yml)
[![License](https://img.shields.io/pypi/l/collective.glossary.svg)](https://pypi.org/project/collective.glossary/)

collective.glossary adds a glossary to a Plone site.
Editors collect terms and their definitions in a glossary.
Readers see the definition of a term as a tooltip where the term appears in the text of a page.

The add-on provides the content types *Glossary* and *Term*.
For Blicca, the server-rendered user interface formerly called Classic UI, it also provides the views of both types and the tooltips.
For Volto, it provides two REST API endpoints.
A frontend add-on uses them to show the tooltips and the glossary.

## Screenshots

The screenshots show Blicca in an older Plone version, when it was still called Classic UI.

![The view of a glossary, with its terms grouped by letter](https://raw.github.com/collective/collective.glossary/master/docs/docs/_static/glossary.png)

*The view of a glossary.*

![A page with a tooltip that shows the definition of a term](https://raw.github.com/collective/collective.glossary/master/docs/docs/_static/usage.png)

*A tooltip on a page.*

![The glossary control panel with the tooltip setting and the enabled content types](https://raw.github.com/collective/collective.glossary/master/docs/docs/_static/controlpanel.png)

*The control panel.*

## Features

- A *Glossary* is a folder for terms, with a rich text field for an introduction.
- A *Term* has a title, variants, a rich text definition, an image, and a comment.
- A variant is another word for the same term, for example a plural or a synonym.
  It gets the same tooltip as the term.
- In Blicca, the view of a glossary lists its terms by their first letter.
  By default, above 30 terms, it shows an A–Z toolbar and one letter at a time.
- In Blicca, the terms get tooltips on the pages of the content types you enable.
- The REST API endpoints `@tooltip_terms` and `@glossary_terms` return the terms for a frontend.
- With plone.app.caching, caching proxies keep both endpoints for readers who are not logged in.
  A change to a term purges them.
- On a multilingual site, glossaries and terms can be linked as translations.
- Translations: English, German, and Dutch.

## Compatibility

collective.glossary supports Plone 6.0, 6.1, and 6.2 on Python 3.10 to 3.13.
Plone 6.2.4 and later need Python 3.11 or later.

From version 4.0, `collective` is a native namespace package.
Version 4 works on Plone 6.2 without `horse-with-no-namespace`.

Plone 6.0 and 6.1 pin zc.buildout 4.
On a site built with it, Python cannot import collective.glossary 4.
The reason is collective.monkeypatcher, a dependency of Plone, which declares the `collective` namespace with `pkg_resources`.
On such a site, install `horse-with-no-namespace` in the virtual environment of the buildout, use zc.buildout 5 or later, or stay on version 3.

Version 3 is maintained on the branch [`3.x`](https://github.com/collective/collective.glossary/tree/3.x).
Version 3 does not declare support for Plone 6.2.
On Plone 6.2, it needs `horse-with-no-namespace` next to it.

## Installation

1. Add `collective.glossary` to the dependencies of your backend, for example in the `pyproject.toml` of your project's policy add-on.
2. Install the dependencies and restart Plone.
   Plone loads the add-on by itself, without a ZCML slug.
3. Open *Site Setup* > *Add-ons* and install *Glossary*.

On a Volto site, also add a frontend add-on to your project.
[Frontends](#frontends) lists them.

On a multilingual site with plone.app.multilingual, *Glossary* and *Term* are translatable.
plone.app.multilingual makes the content types translatable that exist when you install it.
If you installed it before collective.glossary, installing or upgrading collective.glossary adds the behavior *Multilingual Support* (`plone.translatable`) to both types.

Uninstalling *Glossary* in *Site Setup* > *Add-ons* removes its settings and the tooltips of Blicca.
The content types, the glossaries and terms, and the entry in the control panel stay.

## Usage

1. Add a *Glossary* anywhere in the site.
   Contributors, owners, site administrators, and managers may add glossaries and terms.
2. Add a *Term* to the glossary for each word you want to explain.
   Terms can only be added inside a glossary.
3. Fill in the fields of the term:
   - *Glossary Term*: the word as it appears in the text.
   - *Variants*: other words for the same term, one per line.
   - *Definition*: the explanation, as rich text.
   - *Image*: an optional picture.
     Blicca shows it in the view of the glossary and of the term.
   - *Comment*, on the tab *Meta*: a note about the term.
4. Publish the glossary and its terms.
   Readers who are not logged in see only published terms.

In Blicca, the view of a glossary shows its introduction and its terms, sorted by their first letter.
The view of a term shows its image, title, variants, and definition.
On a Volto site, the frontend add-on renders these views.

## Settings

The settings apply to Blicca.
`@glossary_terms` returns them, but the Volto add-ons under [Frontends](#frontends) take their settings from the frontend configuration.

In Blicca, open *Site Setup* > *Add-on Configuration* > *Glossary*.
On a Volto site, open `@@glossary-settings` on the backend, for example `http://localhost:8080/Plone/@@glossary-settings`.
Volto's *Site Setup* does not list this control panel.
Managers and site administrators may change the settings.

| Setting | Default | Effect |
| --- | --- | --- |
| Enable tooltip? | on | Shows the tooltips. |
| Enabled Content Types | Collection, File, Image, Link, News Item, Page | The content types whose pages get tooltips. |
| Maximum before showing A-Z toolbar | 30 | Above this number of terms, the view of a glossary shows an A–Z toolbar. A negative number never shows it. |

The control panel shows the titles of the content types.
`@glossary_terms` returns their names, for example `Document` for *Page*.

## Frontends

### Blicca

collective.glossary shows the tooltips in Blicca by itself.
When tooltips are enabled, a page of an enabled content type loads a script.
The script requests the terms from the view `@@glossary` of the site.
It marks each term in the main text of the page.
A marked term shows its definition in a tooltip.

The tooltips of Blicca have these limits:

- The tooltip opens when the mouse pointer rests on a term.
  Keyboard and touch users cannot open it.
- A term matches only as a whole word with the same upper and lower case.
- Only the text in the main content area gets tooltips.
  The title and the description of a page get none.
- Every page gets the terms of all glossaries of the site.
  On a multilingual site, these are the terms of every language.
- The script loads only at the address of the content itself.
  The edit form and an address ending in `/view` get no tooltips.

### Volto

Volto needs a frontend add-on for the tooltips and the views:

- [`@bluedynamics/plone-glossary`](https://www.npmjs.com/package/@bluedynamics/plone-glossary), with its [documentation](https://bluedynamics.github.io/plone-glossary/).
- [`@rohberg/volto-slate-glossary`](https://github.com/rohberg/volto-slate-glossary).

## REST API

Both endpoints answer `GET` requests on any content object.
They return the terms below that object that the requesting user may view.

### `@tooltip_terms`

`@tooltip_terms` returns the terms for tooltips.
Call it on the navigation root of the page.
A multilingual site then gets the terms of the current language.
Each title and each variant of a term is an entry.
`definition` is a list.
Several terms can share a title.
The definitions are HTML that passed Plone's safe HTML filter.

```http
GET /plone/@tooltip_terms
Accept: application/json
```

```json
{
  "items": [
    {
      "definition": ["<p>Hard Italian cheese made from <strong>sheep's milk</strong>.</p>"],
      "term": "Pecorino"
    },
    {
      "definition": ["<p>Hard Italian cheese made from <strong>sheep's milk</strong>.</p>"],
      "term": "Pecorino Romano"
    }
  ],
  "items_total": 2
}
```

### `@glossary_terms`

`@glossary_terms` returns the terms for the view of a glossary, grouped by their first letter.
It also returns the settings of the control panel.
A letter with an accent counts as the letter without it.
A term whose title is only an emoji, or otherwise has nothing left after this normalization, is grouped under `#`.
`terms` holds the variants.
`description` holds the comment of the term.
`@id` is the path of the term below the site.

`definition` is the same HTML as in `@tooltip_terms`, after Plone's safe HTML filter.
Up to version 3.2.0, it was the definition as entered, without the filter, see [issue 79](https://github.com/collective/collective.glossary/issues/79).

```http
GET /plone/glossary/@glossary_terms
Accept: application/json
```

```json
{
  "items": {
    "P": [
      {
        "@id": "/glossary/pecorino",
        "definition": "<p>Hard Italian cheese made from <strong>sheep's milk</strong>.</p>",
        "description": "",
        "id": "pecorino",
        "terms": ["Pecorino Romano"],
        "title": "Pecorino"
      }
    ]
  },
  "items_total": 1,
  "settings": {
    "enabled": true,
    "enabled_types": ["Collection", "Document", "File", "Image", "Link", "News Item"],
    "maximum_without_az_toolbar": 30
  }
}
```

## Caching

A Volto frontend add-on can request `@tooltip_terms` on every page view, while the terms rarely change.
collective.glossary therefore declares the caching ruleset *Glossary terms* (`collective.glossary.terms`) for both endpoints.
[plone.app.caching](https://github.com/plone/plone.app.caching) applies it.

When plone.app.caching is installed, installing collective.glossary maps the ruleset to *Terse caching*:

| Setting | Value |
| --- | --- |
| Maximum age | 10 seconds |
| Shared maximum age | 300 seconds |
| Only cache for anonymous users | yes |
| Vary | `Accept, Authorization, Origin` |

Upgrading from version 3.1 keeps the operation and the maximum ages you set.
It adds *Only cache for anonymous users* and *Vary*.

A caching proxy keeps the answers for readers who are not logged in for up to 5 minutes.
An answer for a logged-in user may contain unpublished terms.
It gets `Cache-Control: max-age=0, must-revalidate, private`.
Caching proxies do not store it.

Open *Site Setup* > *Caching* to change the settings.
Choose the operation on the tab *Caching operations*.
Change its parameters on the tab *Detailed settings*, in the row *Glossary terms*.

Installing or upgrading also adds *Term* to the content types that plone.app.caching purges.
When plone.app.caching purges a caching proxy, a change to a term purges both endpoints of its glossary and of every folder above it.
It purges them with and without `/++api++`.
A change means editing, publishing, retracting, moving, renaming, or deleting the term, or moving or renaming its glossary or a folder above it.

Nothing purges the following changes.
They reach readers within 5 minutes:

- a new or copied term, until a workflow transition follows
- a change in the glossary control panel

With the usual workflows, a new term becomes visible when you publish it.
Publishing purges.
Answers to requests with a query string are not purged either.

A login without an `Authorization` header, such as the cookie login of Blicca, is not part of `Vary`.
A caching proxy may answer such a user with the answer for readers who are not logged in.
That answer lacks unpublished terms.

If you installed plone.app.caching after collective.glossary, apply the profile `collective.glossary:caching` in the ZMI, under `portal_setup` > *Import*.
Without it, the endpoints send no `Cache-Control` header.

## Upgrading

After you upgrade the package, open *Site Setup* > *Add-ons* and run the upgrade of *Glossary*.

Version 4.0 changes the namespace package.
[Compatibility](#compatibility) describes who is affected.
The [changelog](https://github.com/collective/collective.glossary/blob/master/CHANGELOG.md) lists the changes of each version.

## Development

You need [uv](https://docs.astral.sh/uv/), Make, and Git.

```shell
git clone https://github.com/collective/collective.glossary.git
cd collective.glossary
make install
make test
```

`make install` installs Plone 6.2.3 with Python 3.12.
Choose other versions on the command line:

```shell
make clean
make install PLONE_VERSION=6.1-latest UV_PYTHON=3.10
```

- `make start` starts Plone on `http://localhost:8080`.
- `make create-site` creates the site `Plone` with the add-on installed.
- `make lint` checks the code and fixes what it can.
- `make format` formats the code.
- `make i18n` updates the translations.
- `make help` lists all targets.

Every change that a user can notice needs a news fragment in `news/`.
Name it `<issue number>.<type>.md`, or `+<name>.<type>.md` for a change without an issue.
The types are `breaking`, `feature`, `bugfix`, `internal`, `documentation`, and `tests`.

To release, run `make release` without an active virtual environment.
With one active, `uv` installs the release tools into that environment instead of the one of this project.

## Contributors and license

Report bugs and ideas in the [issue tracker](https://github.com/collective/collective.glossary/issues).
The [contributors](https://github.com/collective/collective.glossary/blob/master/CONTRIBUTORS.md) are listed in `CONTRIBUTORS.md`.
The project is licensed under the GNU General Public License, version 2.
