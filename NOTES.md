# Project Research Notes

## Website Selection

I explored four product websites before selecting one for the SEO audit:

- Basecamp
- Buttondown
- Plausible
- Fathom

I selected **Plausible (https://plausible.io)** for the project.

### Why I selected Plausible

- It is a web analytics product, which fits the marketing intelligence theme.
- Its sitemap contains approximately 171 URLs, making it manageable for a limited crawl.
- The website contains different types of pages, including product, marketing, blog, and other informational pages.
- Its robots.txt file identifies the sitemap location.

### Other websites considered

- **Basecamp:** Its sitemap contained a relatively large number of URLs.
- **Buttondown:** Its sitemap also contained a relatively large number of URLs.
- **Fathom:** Its sitemap.xml points to another sitemap file, so the initial URL count was misleading.

## Initial Observations

- All four websites were accessible during the initial checks.
- Their homepages returned HTTP 200.
- Their pages contained title tags and H1 headings.
- The initial robots.txt checks did not find an exact `Disallow: /` rule.
- A more complete robots.txt analysis will be needed during implementation.

## Questions to Investigate

1. How should the crawler handle pages that require JavaScript rendering?
2. How should the application identify broken internal links?
3. How should robots.txt restrictions be handled?
4. What should happen when a page cannot be accessed?
5. How can the SEO results be converted into useful, prioritized recommendations?
