# collective.glossary

[![PyPI version](https://badge.fury.io/py/collective.glossary.svg)](https://badge.fury.io/py/collective.glossary)
[![Python versions](https://img.shields.io/pypi/pyversions/collective.glossary.svg)](https://pypi.org/project/collective.glossary/)
[![Plone versions](https://img.shields.io/badge/Plone-6.0%20|%206.1%20|%206.2-blue.svg)](https://plone.org)
[![CI](https://github.com/collective/collective.glossary/actions/workflows/ci.yml/badge.svg)](https://github.com/collective/collective.glossary/actions/workflows/ci.yml)
[![License](https://img.shields.io/pypi/l/collective.glossary.svg)](https://pypi.org/project/collective.glossary/)

collective.glossary adds a glossary to a Plone site.
Editors collect terms and their definitions in a glossary.
Readers see the definition of a term as a tooltip wherever the term appears in the text of a page.

The add-on provides the content types *Glossary* and *Term*, a view of the glossary, and the tooltips for Classic UI.
For Volto, it provides two REST API endpoints, which a frontend add-on uses to show the tooltips and the glossary.

## Screenshots

The screenshots show Classic UI.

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
- The view of a glossary lists its terms by their first letter.
  Above 30 terms, it shows an A–Z toolbar and one letter at a time.
- In Classic UI, the terms get tooltips on the pages of the content types you enable.
- The REST API endpoints `@tooltip_terms` and `@glossary_terms` return the terms for a frontend.
- With plone.app.caching, both endpoints are cached for readers who are not logged in, and a change to a term purges them.
- Translations: English, German, and Dutch.

## Compatibility

collective.glossary supports Plone 6.0, 6.1, and 6.2 on Python 3.10 to 3.13.

From version 4.0, `collective` is a native namespace package.
It needs no extra package on Plone 6.2.
On a site built with zc.buildout before version 5, another `collective.*` package can still declare the namespace with `pkg_resources`.
That site then cannot find collective.glossary.
Plone 6.0 and 6.1 pin such a zc.buildout.
On such a site, install `horse-with-no-namespace` in the virtual environment of the buildout, use zc.buildout 5 or later, or stay on version 3.

Version 3 is maintained on the branch [`3.x`](https://github.com/collective/collective.glossary/tree/3.x).
On Plone 6.2, version 3 needs `horse-with-no-namespace` next to it.

## Installation

1. Add `collective.glossary` to the dependencies of your backend, for example in the `pyproject.toml` of your project's policy add-on.
2. Install the dependencies and restart Plone.
   Plone loads the add-on by itself, without a ZCML slug.
3. Open *Site Setup* > *Add-ons* and install *Glossary*.

On a Volto site, also add a frontend add-on to your project, see [Frontends](#frontends).

## Usage

1. Add a *Glossary* anywhere in the site.
   Contributors, owners, site administrators, and managers may add glossaries and terms.
2. Add a *Term* to the glossary for each word you want to explain.
   Terms can only be added inside a glossary.
3. Fill in the fields of the term:
   - *Glossary Term*: the word as it appears in the text.
   - *Variants*: other words for the same term, one per line.
   - *Definition*: the explanation, as rich text.
   - *Image*: an optional picture, shown in the view of the glossary and of the term.
   - *Comment*, on the tab *Meta*: a note about the term.
4. Publish the glossary and its terms.
   Readers only see the terms they may view.

The view of a glossary shows its introduction and its terms, sorted by their first letter.
The view of a term shows its image, title, variants, and definition.

## Settings

Open *Site Setup* > *Glossary* to change the settings.

| Setting | Default | Effect |
| --- | --- | --- |
| Enable tooltip? | on | Shows the tooltips in Classic UI, and tells frontends whether to show them. |
| Enabled Content Types | Collection, Document, File, Image, Link, News Item | The content types whose pages get tooltips. |
| Maximum before showing A-Z toolbar | 30 | Above this number of terms, the view of a glossary shows an A–Z toolbar. A negative number never shows the toolbar. |

`@glossary_terms` returns these settings to frontends.

## Frontends

### Classic UI

collective.glossary shows the tooltips in Classic UI by itself.
When tooltips are enabled, the view of a page of an enabled content type loads a script.
The script requests the terms from the view `@@glossary` of the site and marks each term in the main text of the page.
A marked term shows its definition in a tooltip.
The edit form of a page gets no tooltips.

### Volto

Volto needs a frontend add-on for the tooltips and the view of the glossary:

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
`definition` is a list, because several terms can share a title.
The definitions are HTML that passed Plone's safe HTML filter.

```http
GET /plone/glossary/@tooltip_terms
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

`@glossary_terms` returns the terms for the view of a glossary, grouped by their first letter, and the settings of the control panel.
A letter with an accent counts as the letter without it.
`terms` holds the variants, and `description` the comment of the term.
`@id` is the path of the term below the site.

`definition` is the definition as it was entered, without Plone's safe HTML filter, see [issue 79](https://github.com/collective/collective.glossary/issues/79).
Render the definitions of `@tooltip_terms` instead.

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

Volto requests `@tooltip_terms` on every page view, while the terms rarely change.
Both endpoints therefore use the caching ruleset *Glossary terms* (`collective.glossary.terms`) of [plone.app.caching](https://github.com/plone/plone.app.caching).

When plone.app.caching is installed, installing or upgrading collective.glossary maps the ruleset to *Terse caching*:

| Setting | Value |
| --- | --- |
| Maximum age | 10 seconds |
| Shared maximum age | 300 seconds |
| Only cache for anonymous users | yes |
| Vary | `Accept, Authorization, Origin` |

A caching proxy keeps the answers for readers who are not logged in for up to 5 minutes.
An answer for a logged-in user may contain unpublished terms.
It gets `Cache-Control: max-age=0, must-revalidate, private`.
Caching proxies do not store it.
Change the settings in *Site Setup* > *Caching*, on the tab *Caching operations*, for the ruleset *Glossary terms*.

Installing or upgrading also adds *Term* to the content types that plone.app.caching purges.
When plone.app.caching purges a caching proxy, a change to a term purges both endpoints of its glossary and of every folder above it.
It purges them with and without `/++api++`.
A change means editing, publishing, retracting, moving, renaming, or deleting the term, or moving or renaming its glossary or a folder above it.

These changes reach readers within 5 minutes, because nothing purges them:

- answers requested with a query string
- a new or copied term, until a workflow transition follows
- a change in the glossary control panel

A login without an `Authorization` header, such as the cookie login of Classic UI, is not part of `Vary`.
A caching proxy may answer such a user with the answer for readers who are not logged in, which lacks unpublished terms.

Installed plone.app.caching after collective.glossary?
Apply the profile `collective.glossary:caching` in the ZMI, under `portal_setup` > *Import*.
Without it, the endpoints send no `Cache-Control` header.

## Upgrading

After you upgrade the package, open *Site Setup* > *Add-ons* and run the upgrade of *Glossary*.

Version 4.0 changes the namespace package, see [Compatibility](#compatibility).
The [changelog](https://github.com/collective/collective.glossary/blob/master/CHANGELOG.md) lists the changes of each version.

## Development

You need [uv](https://docs.astral.sh/uv/), Make, and Git.

```shell
git clone git@github.com:collective/collective.glossary.git
cd collective.glossary
make install
make test
```

`make install` installs Plone 6.1.1 with Python 3.10.
Choose other versions on the command line:

```shell
make clean
make install PLONE_VERSION=6.2.3 UV_PYTHON=3.12
```

- `make start` starts Plone on `http://localhost:8080`, and `make create-site` creates a site.
- `make lint` checks the code, and `make format` fixes what it can.
- `make i18n` updates the translations.
- `make help` lists all targets.

Every change that a user can notice needs a news fragment in `news/`, named `<issue number>.<type>.md`.
The types are `breaking`, `feature`, `bugfix`, `internal`, `documentation`, and `tests`.

To release, run `make release` without an active virtual environment.
With one active, `uv` installs the release tools into that environment instead of the one of this project.

## Contributors and license

The [contributors](https://github.com/collective/collective.glossary/blob/master/CONTRIBUTORS.md) are listed in `CONTRIBUTORS.md`.
The project is licensed under the GNU General Public License, version 2.
