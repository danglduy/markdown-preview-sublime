"""Local images, embedded as data: URIs since the page never points back at the document's folder."""
import base64
import html
import os
import re

from .local_files import allowed_roots, resolve_local

# SVG is safe here: inside <img> its scripts never run.
IMAGE_TYPES = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp",
    ".avif": "image/avif", ".svg": "image/svg+xml", ".bmp": "image/bmp", ".ico": "image/x-icon",
}
IMAGE_MAX_BYTES = 10 * 1024 * 1024
IMAGE_SRC = re.compile(r"""<img\b[^>]*?\ssrc\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE)


def embed_local_images(body, file_name, folders):
    """Map each relative <img src> in the rendered HTML to a data: URI of the file it names.

    Only image types are read, and only from the folders the document may refer to.
    """
    roots = allowed_roots(file_name, folders)
    images = {}
    for match in IMAGE_SRC.finditer(body):
        src = html.unescape(next(group for group in match.groups() if group is not None))
        path = None if src in images else resolve_local(src, roots)
        mime = path and IMAGE_TYPES.get(os.path.splitext(path)[1].lower())
        if not mime:
            continue
        try:
            if os.path.getsize(path) > IMAGE_MAX_BYTES:
                continue
            with open(path, "rb") as image:
                images[src] = "data:%s;base64,%s" % (mime, base64.b64encode(image.read()).decode("ascii"))
        except OSError:
            pass
    return images
