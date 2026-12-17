// Public URL shapes. Every post/page is written as <dir>/index.html, so its
// canonical URL always ends with a slash (see content/README.md).
export const postPath = (slug: string) => `/posts/${slug}/`

export const pagePath = (slug: string) => (slug ? `/${slug}/` : "/")
