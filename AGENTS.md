# Blog post formatting

Apply these instructions when writing or editing a post in `content/english/blog/`. The section index (`_index.md`) has its own layout.

## Front matter and title

- Follow the YAML front matter in a neighboring post. Put the visible headline in `title`, a short search title in `meta_title`, and a concise summary in `description`.
- The blog template renders `title` as the page’s H1. Begin the Markdown body with an opening paragraph.
- For a featured image, use the existing `image`, `image_alt`, and `image_credit` fields. Describe the image in the alt text and add attribution when applicable.

## Headings and body text

- Use `##` for each main section. Use `###` only for a subsection of the preceding `##`. Keep heading levels sequential and use concise, descriptive labels in sentence case.
- Let a short post run as a few paragraphs if it does not need sections. Hugo builds the table of contents from the Markdown headings.
- Write body copy as plain Markdown paragraphs, with a blank line between paragraphs and around headings and lists. Keep each paragraph focused on one idea.
- Use bullets for related items, numbered lists for steps, and bold or italics for brief emphasis. Use headings to label sections. Give links descriptive text and use Hugo’s `relref` shortcode for links to other posts.
- Let the shared `.blog-post-prose` styles in `assets/css/custom.css` handle font sizes, line spacing, and reading width. Keep per-post font sizes, inline styles, and layout classes out of the Markdown.

## Before publishing

Run `npm run build` and check the rendered post at desktop and mobile widths. Verify the heading hierarchy, table-of-contents links if present, and featured image details if used. Preserve existing heading anchors when editing a published post.
