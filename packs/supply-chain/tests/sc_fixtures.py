# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
DIGEST = "sha256:" + "a" * 64


def pin_entry(name, **over):
    entry = {"name": name, "image": f"vendor/{name}", "version": "1.2.0", "image_tag": "1.2.0",
             "digest": DIGEST, "pinned_on": "2026-06-20",
             "release": {"repo": f"vendor/{name}", "tag": "v1.2.0", "published_at": "2026-06-01T00:00:00Z"},
             "signature": {"kind": "unsigned-by-vendor", "source": "the vendor's install page"}}
    entry.update(over)
    return entry
