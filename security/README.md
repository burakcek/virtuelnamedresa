# Static portal security notes

GitHub Pages is public and static. Do not add credentials, user records, private keys, or personal membership data to this repository. Authentication and any private actions belong to the existing server application, not these pages.

Each page has a CSP metadata tag that allows its own checked-in script hashes and, on map pages, exactly the pinned Leaflet 1.9.4 script. Arbitrary inline scripts, eval, unsafe object embedding and external form submission are restricted. Existing image-error handlers are allowed only by exact hash. Leaflet JS and CSS use the official integrity values from its quick-start documentation.

After editing HTML or inline scripts, run `python security/update_csp.py --apply`, then `python security/update_csp.py` before deploying. This does not replace server-side protection. GitHub Pages does not permit configuring arbitrary HTTP response headers through a metadata tag; frame-ancestors must be set by a server.

Official references: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP and https://leafletjs.com/examples-v1/quick-start/
