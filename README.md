# Learner Success Network

Official website: https://www.learnersuccess.org

The homepage provides a concise overview. Frameworks, resource collections, tools, research, and participation guidance live on dedicated pages.

Edit Markdown in `content/` and supporting page metadata in `content/extra--*.json`, then run:

    python3 tools/build_site.py

The dependency-free builder writes matching root and `public/` HTML pages, shared navigation, the search index, sitemap, and robots file. Shared styles and browser tools are in `public/site.css` and `public/site.js`. New site content uses absolute URLs from the website root.

Check generated links with `python3 tests/check-links.py`. Preview with `python3 -m http.server 8021`. Browser checks use Playwright with installed Google Chrome: `node tests/site-browser.cjs`. They cover every page at desktop/mobile widths, site search, indicator filtering, reflection downloads, readiness, the reporting simulator, interest-file generation, and legacy homepage fragments.

Draft model, standards, indicators, and tools are working materials. Inquiries use learnersuccessnetwork@outlook.com. The interest form prepares a local download or a mailto draft; visitors review and send in their email app. The website does not collect submissions.

Copyright 2026 Learner Success Network.
