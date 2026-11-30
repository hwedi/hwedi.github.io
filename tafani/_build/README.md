# Tafani corporate website

A bilingual (Arabic / English) corporate website for Tafani Telecommunications & Technology.
Plain HTML, CSS and JavaScript. No build step is needed to view it.

## Open it

Double-click `index.html` (Arabic, right-to-left) or `en/index.html` (English).
Works from a folder or from any web host.

## What is in it

| Page | Arabic | English |
|---|---|---|
| Home (hero, stats, vision, services, partners, blog, call to action) | `index.html` | `en/index.html` |
| Services (3 services, features, how it works, FAQ) | `services.html` | `en/services.html` |
| About (goal, mission, numbers, principles) | `about.html` | `en/about.html` |
| Blog + 3 articles | `blog.html`, `blog/*.html` | `en/blog.html`, `en/blog/*.html` |
| Careers (openings + application form) | `careers.html` | `en/careers.html` |
| Support and distributors (form, distributor finder, FAQ) | `contact.html` | `en/contact.html` |
| 404 | `404.html` | `en/404.html` |

Folders: `css/site.css` (all styles), `js/site.js` (menu, filters, forms), `js/gradient.js` (the animated hero gradient from the original site), `assets/` (logos, illustrations, partner logos, fonts).

## Change the text, then rebuild

All text lives in `_build/build.py`, each string written twice side by side: `t("arabic", "english")`.
After editing, run:

    python3 _build/build.py

This rewrites every `.html` file. (Needs Python 3 and Pillow, which is only used to read image sizes.)
The hero illustration is drawn by `_build/make_hero_art.py`. The `_build` folder starts with an underscore, so GitHub Pages does not publish it.

## Content notes: check before going live

Kept from the original site: the company name, logo, colours, Somar typeface, gradient hero, illustrations, partner logos, the service descriptions, the vision statement, the numbers (9 / 4000+ / 22 / 12000+), the contact form fields, the city and area lists, and the Facebook page.

Written new for this version (replace with real content): the blog articles, the FAQ answers, the feature cards, the "how it works" steps, the four principles, the goal text, and the three job openings (only "Graphic designer" came from the old site).

Please confirm:

- The email address. The old site used both `hello@tafani.ly` and `hello@tafani.com`. This version uses `.ly` (set at the top of `_build/build.py`).
- Whether the numbers and the partner logos may still be shown.
- The licence of the Somar font (it was already in the original repository). Public Sans is open source (SIL OFL, licence file included).

## Portfolio switch

`DEMO = True` at the top of `_build/build.py` adds a "portfolio design concept, not the official website" line to every footer and a `noindex` tag. Set it to `False` for a real launch, then rebuild.

## Forms

The contact and application forms need no server: they check the fields, then open the visitor's email app with a ready message. To send to a real endpoint instead, change the submit handler in `js/site.js`.

## What changed from the old site

- Google Maps API key and script removed (the old key was public in the repository). The map is now an "Open in Google Maps" link.
- Facebook Messenger chat plugin and the Font Awesome kit removed: the site makes no requests to other websites.
- Images converted to WebP, and the 3.6 MB jobs illustration replaced by a 90 KB one. The whole site is about 1 MB.
- Latin letters use Public Sans, because Somar's Latin "k" looks like a capital K. Arabic keeps Somar.
- New hero illustration (the old one had "Lorem ipsum" text baked into it).
- Responsive layout, keyboard and screen-reader support, reduced-motion support.
