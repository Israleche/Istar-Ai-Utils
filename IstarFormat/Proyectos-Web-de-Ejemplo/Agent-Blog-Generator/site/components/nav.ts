import { CONFIG } from "../site.config"
import type { Link } from "../site.config"

// Page URLs end with a slash (/about/); nav hrefs may omit it (/about).
const normalizePath = (path: string) => path.replace(/\/+$/, "") || "/"

const renderNavItem = ({ title, href }: Link, curPath: string) =>
  `<a href="${href}" aria-current=${normalizePath(href) === normalizePath(curPath)}>${title}</a>`

export const renderNavBar = (curPath: string) =>
  `<nav>${CONFIG.NAV.map((link) => renderNavItem(link, curPath)).join(" ")}</nav>`
