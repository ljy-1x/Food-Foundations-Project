# Food Foundations Project agent handoff

Food Foundations Project is a static Hugo site for hands-on nutrition education and food literacy workshops for K–8 students and families across New York City. Production runs on Vercel at [www.foodfoundationsproject.org](https://www.foodfoundationsproject.org/). The source repository is [ljy-1x/Food-Foundations-Project](https://github.com/ljy-1x/Food-Foundations-Project). The site uses Hugo Extended, the checked-in Hugoplate theme, Tailwind CSS v4, and vanilla JavaScript. Form submissions are handled by external services.

## Start here

- Read [AGENTS.md](AGENTS.md) for repository rules, especially blog formatting and the CodeGraph first rule when a `.codegraph/` index exists. When it is absent, use ordinary repository search. [readme.md](readme.md) is the short setup and operations guide.
- Run `git status --short --branch` before editing. Preserve existing changes and check the branch and commit you are working from. Sitepins writes content and media commits, so check for overlapping edits when working on published content.
- The live project is at the repository root. Some inherited Hugoplate notes, npm tasks ending in `:example`, and CMS schema references still mention `exampleSite/`, which is absent in this checkout. Use [package.json](package.json), [hugo.toml](hugo.toml), and the actual source paths below when those notes drift.

## Local development

Install Node.js 24.x with npm, Python 3, Go, and Hugo Extended. [package.json](package.json) declares the Node version. [vercel-build.sh](vercel-build.sh) pins Go 1.27.5 and Hugo Extended 0.161.1 for Linux CI and Vercel. Use native binaries for your local OS. A clean setup needs access to the npm registry and Hugo's Go modules.

```sh
npm ci
npm run dev
```

Open [localhost:1313](http://localhost:1313/). The dev script runs the theme generator in watch mode alongside Hugo. `npm run preview` starts a minified, production-mode Hugo server for local inspection.

```sh
npm run build
npm test
```

The build generates theme CSS and runs Hugo with garbage collection, minification, template metrics, and static synchronization. The test command checks the files already in `public/`, so run the build first. Use a fresh output directory or clean build checkout when verifying deleted or renamed pages, since stale generated files can hide broken links. To check a separate output directory, run `python3 scripts/check-site.py /path/to/output`.

## Where to make changes

| Task | Source |
| --- | --- |
| Homepage copy, hero, calls to action | [content/english/_index.md](content/english/_index.md) and [home.html](themes/hugoplate/layouts/home.html). The homepage also loads stats and testimonials from `content/english/sections/`. |
| Curriculum and program pages | The route's `content/english/<section>/_index.md` and its matching theme layout. [curriculum.html](themes/hugoplate/layouts/curriculum.html) pulls content from `sections/curriculum_description`, `sections/curriculum`, and `sections/curriculum_weeks`. Food Exploration, Nutritional Literacy, and Family & Community Engagement use similar fragments. Files under [sections](content/english/sections/) feed templates via `site.GetPage` and are configured to stay out of standalone output. |
| About, family resources, legal pages | [content/english](content/english/). The family resources page selects [resources.html](themes/hugoplate/layouts/resources.html) through front matter. Privacy policy and terms are standalone Markdown pages. |
| Blog | [content/english/blog](content/english/blog/), [blog/list.html](themes/hugoplate/layouts/blog/list.html), [blog/single.html](themes/hugoplate/layouts/blog/single.html), and [blog-card.html](themes/hugoplate/layouts/_partials/components/blog-card.html). |
| Team and author links | [content/english/meet-the-team](content/english/meet-the-team/) and its theme templates. [author-profile.html](themes/hugoplate/layouts/_partials/components/author-profile.html) matches a post's `author` to a team page's exact `title`. |
| Header, footer, navigation | [menus.en.toml](config/_default/menus.en.toml), [params.toml](config/_default/params.toml), [social.json](data/social.json), and the theme's [header](themes/hugoplate/layouts/_partials/essentials/header.html) and [footer](themes/hugoplate/layouts/_partials/essentials/footer.html). The [base layout](themes/hugoplate/layouts/baseof.html) owns the page shell and skip-link target. |
| Contact and workshop requests | [contact.html](themes/hugoplate/layouts/contact.html) uses the Formspree action in `params.toml`. The navigation CTA in `params.toml` and homepage CTAs in `content/english/_index.md` point to public Google Forms. |
| Site settings, search, and modules | [hugo.toml](hugo.toml) sets the canonical origin, language defaults, outputs, pagination, and Hugo build options. [config/_default](config/_default/) contains language settings, feature flags, menus, and module imports. [i18n/en.yaml](i18n/en.yaml) holds translation strings. Search uses the generated `searchindex.json`. |
| SEO and crawl behavior | [layouts/_partials/essentials](layouts/_partials/essentials/) overrides the theme head and handles canonicals, descriptions, Open Graph and Twitter cards, social images, and JSON-LD. [layouts/robots.txt](layouts/robots.txt) controls sitemap discovery. |
| Sitepins editorial setup | [.sitepins/config.json](.sitepins/config.json) maps content, media, static files, and theme layouts. Check [.sitepins/schema](.sitepins/schema/) if changing fields used in the editor. |

Hugo uses the site-level files in [layouts](layouts/) when they override files at the same relative path in [themes/hugoplate/layouts](themes/hugoplate/layouts/). Start with the root override when both paths exist. The theme is checked into this repository. Module imports supply shared features including images, search, and tables of contents. Dependency changes should include the relevant manifests and lockfiles, `package.json` with `package-lock.json` or `go.mod` with `go.sum`.

## Styling, JavaScript, and images

- [assets/css/custom.css](assets/css/custom.css) is the site stylesheet for page-specific rules, shared blog prose, focus treatment, and reveal motion. The theme's [main.css](themes/hugoplate/assets/css/main.css) is the Tailwind v4 entry point. The [style partial](themes/hugoplate/layouts/_partials/essentials/style.html) compiles it through Hugo Pipes.
- Edit [data/theme.json](data/theme.json) for design tokens. [themeGenerator.js](scripts/themeGenerator.js) writes `themes/hugoplate/assets/css/generated-theme.css`. Regenerate that file using the script. Hugo also generates `hugo_stats.json` for the Tailwind pipeline. Both files are tracked, so inspect generated diffs and keep changes tied to your edits. `public/`, `resources/`, and `node_modules/` are ignored.
- [themes/hugoplate/assets/js/main.js](themes/hugoplate/assets/js/main.js) handles shared browser behavior, including reveal effects. Some curriculum behavior lives in [curriculum.html](themes/hugoplate/layouts/curriculum.html). When changing motion, verify that content stays readable with reduced motion and that interactive elements remain keyboard accessible.
- Put source images in [assets/images](assets/images/) and follow the nearest template or post's image path convention, typically `/images/...`. The theme's `image` partial can resize images from Hugo resources. Use [static](static/) for files that need to be copied through at a fixed URL. Check alt text, cropping, and the generated social image when changing blog media.

## Writing or editing a blog post

1. Use neighboring YAML front matter and [AGENTS.md](AGENTS.md). Set the visible headline in `title`, a short search title in `meta_title`, a concise `description`, and the intended `date`, `author`, `categories`, `tags`, and `draft` status. Future-dated and draft posts are excluded from a normal production build.
2. Use `image`, `image_alt`, and `image_credit` when a featured image needs them. The image credit supports Markdown links.
3. Open with a paragraph. The template supplies the H1. Use `##` for main sections and `###` for subsections when useful, with plain Markdown and descriptive links. Use Hugo's `relref` shortcode for links to other posts. Keep typography and layout in the shared `.blog-post-prose` stylesheet.
4. Preserve published heading anchors and URLs. If a route needs to move, check Hugo aliases and all inbound links. Run the production build and smoke tests, then inspect the article at desktop and mobile widths, including the heading hierarchy, table-of-contents links, and featured image.

## Verification, deployment, and recovery

- [scripts/check-site.py](scripts/check-site.py) uses the Python standard library. It checks sitemap pages plus `404.html`, one H1 and a main-content target, robots directives, canonical URLs, descriptions, social images, JSON-LD, local links and anchors, search data, and contact form markup. Verify external destinations and interactive behavior in a browser. Use public form URLs and check the contact form without submitting a live request unless that test is authorized.
- For layout or behavior changes, open the changed routes at desktop and mobile widths. Check related components that share the edited template or styles. For navigation or accessibility changes, test keyboard focus, the skip link, mobile navigation, and relevant reduced-motion behavior.
- [GitHub Actions](.github/workflows/main.yml) checks pull requests, pushes to `main`, and manual runs. It uses the Node version in `package.json`, runs `bash vercel-build.sh`, then runs `npm audit --audit-level=high`. [vercel.json](vercel.json) uses the same build script, publishes `public/`, and serves `/404.html` with a 404 status for missing paths. The Netlify, Amplify, GitLab, and devcontainer configs are older Hugoplate setup references. Use Vercel and GitHub Actions as the production and CI references.
- The Vercel build script enables Web Analytics and Speed Insights for production and sets `HUGO_PARAMS_NOINDEX=true` for previews. Preview output omits the sitemap directive in `robots.txt`. Taxonomy and term archives remain accessible through blog categories and tags, with `noindex` and no sitemap entries. The 404 is also `noindex`. Keep the configured production origin and the smoke check's expected origin aligned if the domain changes.
- Inspect a Vercel preview before shipping visible changes. If production breaks, [readme.md](readme.md#deploy-and-recover) documents the procedure. Restore the last good Vercel deployment, verify the homepage, blog, contact page, and a missing URL, then fix or revert the offending commit on `main`.

## Checkout when this handoff was written

The working tree was clean before this file was added. Local `main` was at `7ce6789` (container shadows and centered curriculum image), two commits behind the locally cached `origin/main` reference at `6108acf`. Those two commits touch reveal-animation timing in `assets/css/custom.css`. This snapshot comes from local Git metadata. Check current branch and remote state before making changes that depend on the latest CSS, and avoid building deployable output from stale source.
