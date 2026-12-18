---
# Copy this file into _sessions/ as  YYYY-MM-DD-short-name.md
# (e.g. 2027-02-18-the-alchemist.md). The "short-name" becomes the URL:
# /books/short-name/  — use Latin letters, digits and dashes only.
# Put photos in  assets/sessions/short-name/  (same short-name).
# Delete any line you don't need, but keep category and genre: every session needs both.
# See README.md ("Categories and genres") for the allowed values.

title: Book or session title
title_alt:                     # optional: title in the other language
book_author: Author name       # only for a book, play, paper or booklet; delete for other sessions
translator:                    # optional
date: 2027-02-18 18:00         # meeting date & time (Kingston time)
lang: en                       # en = English page · fa = Persian (right-to-left)
category: [book]               # book · discussion · film (movie nights) · social · talk (talks & workshops). First is the main one; add a second if it was both, e.g. [book, talk]
genre: [Fiction]               # subject; the first shows on the card, Classic goes last. Fiction · Drama · Classic · Biography & Memoir · History · Politics · Society · Philosophy · Psychology · Self-help · Science · Technology · Economics · Culture · Community
pages: 250
published: 1999
host: Name
location:                      # optional, defaults to the usual meeting place
rating:                        # club rating out of 5, after the meeting (e.g. 4.5)
summary: >-
  One or two sentences shown on cards and at the top of the page.
image:                         # optional cover: /assets/sessions/short-name/cover.jpg
# book: false                  # only if book_author is set but this is not a book (a talk, a paper): leaves it out of "books discussed"
# book_key: short-name         # only if this book was read before under another name: the first session's short-name
# shelf: culture               # only to override the cover colour: fiction · mind · culture · practical · history · ideas
resources:
  - title: A useful link
    url: https://example.com
    type: article              # article · video · podcast · pdf · translation…
    note: optional one-line note
quotes:
  - text: "A favourite passage."
    page: 42
questions:
  - A discussion question?
gallery:
  - src: photo-1.jpg           # file inside assets/sessions/short-name/
    caption: What's happening in the photo
---

Write the meeting notes here in Markdown (English or فارسی).

## A heading

Paragraphs, **bold**, *italic*, > quotes, lists, links and images all work.
A Farsi paragraph inside an English page is detected and shown right-to-left automatically.
