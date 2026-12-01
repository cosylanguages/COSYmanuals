# Vendored ecosystem strip

Source: `https://cosylanguages.github.io/COSYlanguages/`

| File | SHA-384 (base64) |
|---|---|
| `ecosystem-strip.js` | `utUmQe3xXk5Lu7OLhh8xsHPoox32i7JKu8h0e6duQTY2KHBfmoFAMZ3mQxgd/yNQ` |
| `ecosystem-strip.css` | `b1D9Vu88sDgZWlLkFzUIQHTm5uGZlgDA9A22NwDB3iLBgEVShObJyU+Cwpp0wWPm` |

The strip used to load from the `COSYlanguages` repository on every manual page. That made an
unversioned cross-repo script part of this site's runtime, and an SRI pin broke the moment the
upstream file changed. The files are copied here so the manual site can deploy independently.

Refresh with:

```bash
python3 scripts/vendor_ecosystem_strip.py --update
python3 scripts/vendor_ecosystem_strip.py --apply
```

`--check` fails if any live page still points at the cross-repo URL or if a vendored file is missing.
