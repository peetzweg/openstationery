# Open Stationery launch notes

## Name and domain

Open Stationery leaves room for calendars, letter paper and checklists. Keep specific terms such as “printable 2027 wall calendar” in individual page titles. Google treats terms in a domain as one input and limits the influence of exact matches. [Google Search ranking systems](https://developers.google.com/search/docs/ranking/ranking-systems-guide)

Registry checks on 29 December 2026 used the [IANA RDAP bootstrap](https://data.iana.org/rdap/dns.json). A missing record is a lead. Registrars may reserve a name or require premium pricing, and registrations change. No domain was purchased. This research does not establish trademark clearance.

| Candidate | Registry response | Recommendation |
|---|---|---|
| [openstationery.com](https://rdap.verisign.com/com/v1/domain/openstationery.com) | No record | First choice for a general audience |
| [openstationery.app](https://pubapi.registry.google/rdap/domain/openstationery.app) | No record | Good fit for the browser editor |
| [openstationery.org](https://rdap.publicinterestregistry.org/rdap/domain/openstationery.org) and [openstationery.studio](https://rdap.identitydigital.services/rdap/domain/openstationery.studio) | No records | Community or design alternatives |
| [openprintables.app](https://pubapi.registry.google/rdap/domain/openprintables.app) | No record | Broader, less specific to paper |
| [opentemplates.app](https://pubapi.registry.google/rdap/domain/opentemplates.app) | No record | [Total.js](https://pages.totaljs.com/opentemplates/) uses OpenTemplates |
| [openpaper.app](https://openpaper.app/) and [openprints.app](https://pubapi.registry.google/rdap/domain/openprints.app) | Registered | OpenPaper is already active. [OpenPrints](https://www.openprints.com/) sells prints |

## Competition

[Canva](https://www.canva.com/calendars/templates/) offers a broad editing experience and [checklist templates](https://www.canva.com/checklists/templates/). [Printable Paper Kit](https://printablepaperkit.com/) and [Printable Park](https://www.printablepark.com/) organise free printable resources by use. [Papierly](https://papierly.com/en) is another direct template discovery reference.

Lead with a small edited selection. Show the pen test, typeface and print scale on the design page. Keep exact ink settings, editable vector output and local photo processing easy to find. These are concrete benefits visitors can try before downloading.

## New Year traffic

Keep the gallery on Cloudflare Pages. The entire static site, including artwork, is independent of the Print room. [Pages static requests are free and unlimited](https://developers.cloudflare.com/pages/functions/pricing/). The [Pages limits](https://developers.cloudflare.com/pages/platform/limits/) include 20,000 files for a Free project and 25 MiB per file. Check each specimen volume separately. The original combined PDF remains available for existing links.

The activity service has a separate budget. On the Free plan, [Workers](https://developers.cloudflare.com/workers/platform/pricing/) include 100,000 requests per day. [SQLite Durable Objects](https://developers.cloudflare.com/durable-objects/platform/pricing/) include 100,000 daily requests and 100,000 written rows per day. These allowances are shared with other workloads on the same account. Each report updates several rows and an index. Crossing the row allowance is possible well before 100,000 downloads. A WebSocket connection, a CORS preflight and retries can add more requests. A single room also has to broadcast each update to every connected reader.

A visitor can browse, star and export during a feed outage. The browser only connects to live updates after Live is opened. Reconnects use backoff with jitter and a retry cap. Check Worker requests, Durable Object writes and latency in Cloudflare before a campaign. If demand grows, batch counters, cache snapshots and partition fan-out. Evaluate paid capacity only with measured traffic and cost approval.

Coolify would introduce an origin to patch, monitor and protect on cache misses. Reserve it for future server-only tasks or a measured bottleneck. If needed, put Cloudflare in front, cache immutable artwork and keep activity and personalised content out of the shared cache. Move oversized public books to separate volumes or object storage. Personal photos do not need a storage service.
