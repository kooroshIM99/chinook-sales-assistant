---
name: weekly-newsletter
description: "Create the weekly ‘This Week in Music’ newsletter using current genre research, Chinook catalog recommendations, citations, and a polished HTML deliverable."
---

# Weekly Newsletter Playbook

## Workflow

1. Choose three distinct genres represented in Chinook. Ask `chinook-analyst` for suitable genres
   and two catalog recommendations per genre, including TrackId, track, artist, and album.
2. If `genre-researcher` is available, launch one independent task per genre in the same turn so
   research runs in parallel. Ask each researcher for two current stories from the last 14 days,
   with title, date, concise summary, and direct URL. If it is unavailable, state that current-news
   research is disabled and build a catalog spotlight without fabricating news.
3. Reject irrelevant, duplicate, undated, or weakly sourced stories. Never present search snippets
   as direct quotations.
4. Write Markdown with: title/date, short introduction, one section per genre, sourced current news,
   Chinook listening recommendations, and a closing call to action.
5. Keep every citation as a clickable Markdown link adjacent to its claim.
6. Call `markdown_to_html` and save as `newsletter-YYYY-MM-DD.html` in `/outputs/`.
7. Report the saved path, genres, and any research limitations.

Do not include customer personal data or sales figures in the newsletter.
