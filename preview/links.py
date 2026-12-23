"""Links to local files, as full file:// addresses since the preview sits in a temp folder, not the document's."""
import html
import os
import pathlib
import re
import urllib.parse

from .local_files import allowed_roots, resolve_local

LINK_HREF = re.compile(r"""<a\b[^>]*?\shref\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE)


def resolve_local_links(body, file_name, folders):
    """Map each relative <a href> in the rendered HTML to the file:// address of the file it names."""
    roots = allowed_roots(file_name, folders)
    links = {}
    for match in LINK_HREF.finditer(body):
        href = html.unescape(next(group for group in match.groups() if group is not None))
        path = resolve_local(href, roots)
        if path and os.path.isfile(path):
            url = urllib.parse.urlsplit(href)
            # Keep "?page=2" and "#section" for the file that opens.
            links[href] = pathlib.Path(path).as_uri() + urllib.parse.urlunsplit(("", "", "", url.query, url.fragment))
    return links
