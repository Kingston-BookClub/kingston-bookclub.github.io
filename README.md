# Kingston Book Club · گروه کتاب‌ باز کینگستون

A bilingual (English / فارسی) book-club website for GitHub Pages. It is built
with Jekyll and plain modern CSS. The only JavaScript is a few lines that
remember the light/dark theme choice, a small script that sends the forms
without leaving the page, one that picks the random quote on the home page, one
that pages the Library, and the optional visit counter (below); everything
else works without it.

## Add a book or session (in the browser)

1. Open the `_sessions/` folder on GitHub and choose **Add file → Create new file**.
2. Name the file `YYYY-MM-DD-short-name.md`, for example `2027-02-18-the-alchemist.md`.
   The `short-name` becomes the page address `/books/short-name/`. Use only Latin
   letters, digits and dashes in it.
3. Paste in [`_templates/session-template.md`](_templates/session-template.md), fill
   in the fields, and delete any you don't need.
4. Commit. The site rebuilds itself in about a minute.

To add photos, open `assets/sessions/`, choose **Add file → Upload files**, and
upload them into a folder named after the same `short-name`. Then list them
under `gallery:` by file name. To add a cover image, upload it to that folder
too and set `image: /assets/sessions/short-name/cover.jpg`. If you don't set an
image, the site draws a tiled cover with the book's title.

The site works out each session's status from its date:

- **Upcoming:** a session with a future date appears as "Next meeting" on the
  home page and gets calendar buttons.
- **Past:** once the date passes, the session moves to "Recently read" and
  into the year archive.

### Persian (Farsi) pages
- Put `lang: fa` in the front matter. The page then switches to right-to-left,
  uses Persian labels and digits, and uses the Persian font.
- A Persian paragraph inside an English page shows right-to-left on its own.
  To mark a longer block explicitly, wrap it like this:
  ```html
  <div lang="fa" dir="rtl" markdown="1">
  ...متن فارسی
  </div>
  ```

## Front matter reference

| field | meaning |
|---|---|
| `title`, `title_alt` | title, and an optional title in the other language |
| `book_author`, `translator` | shown under the title (`book_author` only for sessions about a book, play, paper or booklet) |
| `book_key`, `book` | optional, for the “books discussed” number on the home page. See [Categories and genres](#categories-and-genres) |
| `date` | meeting date and time (Kingston time), e.g. `2027-02-18 18:00` |
| `lang` | `en` or `fa` |
| `category` | **required.** The kind of session, as a list: `book`, `film`, `talk`, `discussion`, `social`. The first is the main one; see [Categories and genres](#categories-and-genres) |
| `genre` | **required.** The subject, as a list; the first one shows on the Library card. See [Categories and genres](#categories-and-genres) |
| `pages`, `published`, `host`, `location`, `rating` (0–5) | optional facts |
| `summary` | one or two sentences, shown on cards and in the page header |
| `image` | optional cover image |
| `shelf` | optional cover colour override (`fiction`, `mind`, `culture`, `practical`, `history`, `ideas`); normally derived from `genre` via `_data/shelves.yml` |
| `resources` | list of `title`, `url`, `type`, `note` |
| `quotes` | list of `text`, `page` |
| `questions` | discussion questions |
| `gallery` | list of `src`, `caption` |

### Categories and genres
Every session has a **category** (what kind of evening it was) and a **genre**
(what it was about). Both are lists, and both become filters on the Library page.

**Category** (`category: [book]`): the first entry is the main one. Add a second
when the evening was both, for example `[book, talk]` for a book with a member's
presentation, or `[book, film]` when the film was watched too. The labels are
in [`_data/categories.yml`](_data/categories.yml), shown on the Library page in
alphabetical order.

| key | label | use it for |
|---|---|---|
| `book` | Book | reading discussions: books, plays, stories, essays, booklets |
| `discussion` | Discussion | open or topical discussions, podcast conversations, planning meetings |
| `film` | Movie Nights | films, documentaries and screenings |
| `social` | Social | hikes, potlucks, outings, game nights |
| `talk` | Talks & Workshops | talks, presentations and workshops |

**Genre** (`genre: [Fiction, Classic]`): the subject. The first one is shown on
the Library card, so put the main subject first and `Classic` last. Use one of:
Fiction, Drama, Classic, Biography & Memoir, History, Politics, Society,
Philosophy, Psychology, Self-help, Science, Technology, Economics, Culture,
Community (hikes, potlucks and other social evenings).

**Cover colour** comes from the first matching genre in
[`_data/shelves.yml`](_data/shelves.yml), so every part of a series looks the
same. Use `shelf:` only to override one session.

**Home-page numbers**
- *Books discussed* counts distinct works, not sessions. Parts of one book
  (`-pt1`, `-pt2`) count once. Give `book_key` the first session's file name
  (without the date and `.md`) when the same book comes back later under a
  different name, and put `book: false` on a session that has a `book_author`
  but is not a book (a talk, a paper). A session about two books still counts as
  one.
- *Talks & workshops* and *movie nights* count the sessions that have that
  category (a session with two categories counts in both). *Sessions held*
  counts every past session. The `+` means "at least".

## Site settings

Edit [`_config.yml`](_config.yml) to set the club name, the meeting place and
map, social links and the club email (`club.email`). The address appears only
as an "Email us" link, never as plain text; the forms below are the main way
to reach the club, and they keep the inbox out of most spam.

### Contact and "Suggest a book" forms
Both forms (`/contact/` and `/suggest/`) are sent by [Formspree](https://formspree.io).
1. Sign up (free: 50 messages a month) with the club's email address.
2. Create a form and copy its endpoint, e.g. `https://formspree.io/f/abcdwxyz`.
3. Paste it into `club.form_endpoint` in `_config.yml` and commit.
   (It is already set; repeat only if you ever replace the form.)

If the endpoint is empty, both pages show a short "being set up" note instead
of a form. Suggestions arrive as private emails; nothing is posted publicly.
In Formspree's dashboard you can add a second recipient or turn on reCAPTCHA.
The forms also carry a hidden spam-trap field.

### Visit statistics
The site can count visits with [GoatCounter](https://www.goatcounter.com): no
cookies, no personal data, so no consent banner. Sign up, then put your site
code (the `xyz` in `xyz.goatcounter.com`) into `analytics.goatcounter`. It only
runs on the live site, never in local preview, and a short note appears in the
footer. To keep your own visits out, open the live site once and run
`localStorage.setItem('skipgc', 't')` in the browser console. Leave the
setting empty to turn statistics off.

The menu is in `_data/navigation.yml`. The quotes shown at random on the home
page (a new one on every load) are in `_data/quotes.yml`, the session categories
in `_data/categories.yml`, the cover colours in `_data/shelves.yml`, and the
English/Persian UI labels in `_data/i18n.yml`.

## Fonts
All fonts are self-hosted in `assets/fonts/` (open-licensed, no Google
requests): **Cormorant Garamond** for headings, **Literata** for body text and
**Vazirmatn** for Persian. IRANSans is a commercial font from fontiran.com. To
use it, put the licensed `.woff2` files in `assets/fonts/` (see the README
there) and set `iransans: true`.

## Ornaments
The decorative SVGs use Achaemenid motifs: the 12-petal Persepolis rosette,
the lotus-and-bud frieze (a fine line version is used as the separator), a rosette band, and book covers crowned with stepped
merlons. They sit on a glazed turquoise tile wall. All of them are generated by
`_tools/ornaments.py` from a single palette. Change the colours at the top of
the script and run `python3 _tools/ornaments.py`.

The home-page medallion has an open book at its centre, ringed by Ferdowsi's
verse «توانا بود هر که دانا بود / ز دانش دل پیر برنا بود». The verse is
set in Lalezar (kept in `_tools/fonts/`) and converted to outlines, so the
image needs no web fonts. Regenerating it needs two extra Python packages:
`pip install fonttools uharfbuzz brotli`. The medallion is written three
times: `medallion.svg` (whole), and `medallion-ring.svg` plus
`medallion-core.svg` for the hero, where only the inner rosette turns.

## Deploy to GitHub Pages
1. Create a repository. If you name it `<account>.github.io`, the site is
   served at `https://<account>.github.io`. Otherwise it is served at
   `https://<account>.github.io/<repo>/`; in that case set
   `baseurl: /<repo>` in `_config.yml`.
2. Push this folder, then go to **Settings → Pages → Build from branch** and
   choose `main` / `root`.
3. Set `url:` in `_config.yml` to the final address. A custom domain also works.

> GitHub Pages rebuilds only when you push. "Upcoming" and "past" are worked
> out at build time, so after a meeting, any small commit (for example adding
> its photos) moves it into the archive.

## Preview locally
```bash
docker run --rm -p 4000:4000 -v "$PWD":/srv/jekyll jekyll/jekyll:pages jekyll serve --host 0.0.0.0
# then open http://localhost:4000
```
If you have Ruby installed instead: `bundle install && bundle exec jekyll serve`.

## What's included
- Home page: tiled hero with the medallion, next-meeting card with a
  scalloped date tile, recent sessions, club numbers (books discussed, talks &
  workshops, movie nights, sessions held, years of reading), a random quote on
  every load, and "how it works".
- Library: every session on an arched cover, with language, category and genre
  filters done in pure CSS (`:has()`). It shows 30 per page, with page buttons
  above and below the list and a live count, using a small script.
- Meetings: an upcoming and per-year timeline, plus a calendar feed
  (`/calendar.ics`, with `webcal://` subscribe links) and an "Add to Google
  Calendar" button for each upcoming book.
- Session pages: facts, rating, resources, quotes, discussion questions, a
  photo gallery with a popover lightbox, previous/next links, a
  reading-progress bar, and print styles for discussion guides.
- About (with FAQ), Contact (form, map, links), a private Suggest-a-book form
  and a custom 404 page.
- An Atom feed of new books (`/feed.xml`, works in any RSS reader), SEO and social-card tags, and a
  sitemap.
- Light and dark themes (a switch in the header; follows the system setting
  until a visitor picks one), a responsive layout from phone to desktop, and
  cross-page view transitions in supporting browsers.


## Sample session entry

```
---
# ---- SAMPLE SESSION: -------------------------------------
title: The Little Prince
title_alt: شازده کوچولو
book_author: Antoine de Saint-Exupéry
translator:
date: 2026-10-15 18:00
lang: en
category: [book]
genre: [Fiction, Classic, Philosophy]
pages: 96
published: 1943
host: Sara
rating: 4.5
summary: >-
  A pilot stranded in the desert meets a small traveller from a distant
  asteroid. A tiny book about friendship, loss and seeing with the heart.
# image: /assets/sessions/the-little-prince/cover.jpg   # optional cover
resources:
  - title: The author's life (Wikipedia)
    url: https://en.wikipedia.org/wiki/Antoine_de_Saint-Exup%C3%A9ry
    type: article
  - title: Persian translation by Ahmad Shamlou
    url: https://fa.wikipedia.org/wiki/شازده_کوچولو
    type: translation
    note: The translation many of us grew up with.
quotes:
  - text: "It is only with the heart that one can see rightly; what is essential is invisible to the eye."
    page: 63
  - text: "You become responsible, forever, for what you have tamed."
    page: 64
questions:
  - Why do the grown-ups never understand drawing number one?
  - What does the fox mean by *taming*, and who tames whom in the story?
  - The rose is vain and demanding — why does the prince still love her?
  - Is the ending sad, hopeful, or both?
gallery:
  - src: meeting-1.svg
    caption: Twelve of us around the big table in Walter Light Hall
  - src: meeting-2.svg
    caption: Sara's hand-drawn boa constrictor
  - src: meeting-3.svg
    caption: Comparing three translations
  - src: meeting-4.svg
    caption: Tea and baklava
  - src: meeting-5.svg
    caption: The book exchange shelf
---

Our first book of the autumn was a short one, chosen on purpose: almost everyone
had read *The Little Prince* as a child, and we wanted to see how it reads now.

## What we talked about

We started with the famous drawing of the elephant inside the boa constrictor and
quickly got into the book's quiet argument with adulthood — the businessman counting
stars, the king ruling nothing, the geographer who never leaves his desk.

> "Grown-ups never understand anything by themselves, and it is tiresome for
> children to be always and forever explaining things to them."

Several members read the same passages in **Shamlou's Persian translation**, which
started a lovely detour into how *taming* became «اهلی کردن».

شازده کوچولو برای بسیاری از ما یادآور کودکی بود؛ این بار اما آن را با چشم دیگری خواندیم.

## Next time

We voted for a Persian classic for November — see you there!
```