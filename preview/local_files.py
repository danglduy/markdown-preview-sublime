"""Which local files a document may refer to, for embedding its images and opening its links."""
import os
import urllib.parse


def is_within(path, root):
    try:
        return os.path.commonpath([path, root]) == root
    except ValueError:  # different drives on Windows
        return False


def allowed_roots(file_name, folders):
    """The document's folder first, then the Sublime project folders that contain it."""
    doc_dir = os.path.realpath(os.path.dirname(file_name))
    return [doc_dir] + [root for root in map(os.path.realpath, folders) if is_within(doc_dir, root)]


def resolve_local(address, roots):
    """The real path a relative address names, or None if it isn't relative or leads outside the allowed folders.

    Like VS Code's preview, so a hostile document can't reach ~/.ssh/id_rsa with "../../" or through a symlink.
    """
    try:
        url = urllib.parse.urlsplit(address)
        relative = urllib.parse.unquote(url.path)
        # Checked after decoding: on Windows, even looking up an encoded \\server\share would contact that server.
        if url.scheme or url.netloc or not relative or relative.startswith(("/", "\\")):
            return None
        path = os.path.realpath(os.path.join(roots[0], relative))
    except ValueError:  # malformed address, or a null byte in the path
        return None
    return path if any(is_within(path, root) for root in roots) else None
