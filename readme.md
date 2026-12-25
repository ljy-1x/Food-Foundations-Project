# Food Foundations Project

The Food Foundations Project website is a static Hugo site for NYC nutrition education. Vercel hosts the production site at [foodfoundationsproject.org](https://www.foodfoundationsproject.org/).

## Run it locally

Install Node.js 24 with npm, Go, Python 3, and Hugo Extended. See [vercel-build.sh](vercel-build.sh) for the Go and Hugo versions used on Vercel.

```sh
npm ci
npm run dev
```

The development server runs at [localhost:1313](http://localhost:1313/). Run `npm run build` followed by `npm test` to build and check the generated site in `public/`. The checks cover crawl files, canonical URLs, social and structured metadata, internal links and anchors, and key page elements.

## Edit the site

- Edit pages under `content/english/` and posts under `content/english/blog/`.
- Put source images in `assets/images/` so Hugo can generate display sizes.
- Shared styles are in `assets/css/custom.css`. Theme templates are in `themes/hugoplate/layouts/`, with site overrides in `layouts/`.
- Commit updates to `package-lock.json` and `go.sum` with dependency changes.

## Deploy and recover

GitHub Actions builds and checks pull requests and pushes to `main`. Vercel runs the same build and smoke tests before serving a deployment. Web Analytics and Speed Insights run on Vercel production builds.

Use a Vercel preview to check navigation and changed pages at desktop and mobile widths. The contact form uses Formspree. Workshop requests and sign-ups use Google Forms.

If a production deploy breaks the site, use Vercel’s [Instant Rollback](https://vercel.com/docs/instant-rollback) to restore the last good production deployment. Check the homepage, blog, contact page, and a missing URL to verify recovery. Then revert or fix the offending commit in `main` before deploying again.
