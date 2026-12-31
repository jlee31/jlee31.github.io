"""Build the Photos page and one album page per folder."""

from html import escape
from pathlib import Path
from urllib.parse import quote


IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif"}
START = "<!-- albums:start -->"
END = "<!-- albums:end -->"


def album_card(album, images):
    name = escape(album.name)
    folder = f"photos/{quote(album.name, safe='')}"
    previews = "\n".join(
        f'                    <img src="{folder}/{quote(image.name, safe="")}" alt="" loading="lazy">'
        for image in images[:3]
    )
    count = "1 photo" if len(images) == 1 else f"{len(images)} photos"
    return f"""            <a class="album-card" href="{folder}/index.html">
                <div class="album-preview">
{previews}
                </div>
                <h2>{name}</h2>
                <p class="photo-count">{count}</p>
            </a>"""


def album_page(album, images):
    name = escape(album.name)
    photos = []
    for image in images:
        url = quote(image.name, safe="")
        label = escape(image.stem.replace("_", " ").replace("-", " "))
        photos.append(f"""            <a href="{url}">
                <img src="{url}" alt="{label}" loading="lazy">
            </a>""")
    gallery = "\n".join(photos)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <link rel="icon" href="../../favicon.ico">
    <link rel="icon" type="image/png" sizes="32x32" href="../../jl-32.png">
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="../../style.css">
    <title>{name} · Photos · Joseph Lee</title>
</head>
<body>
    <header class="site-header">
        <a class="home" href="../../index.html">jlee31.com</a>
        <a href="../../photos.html">All albums</a>
    </header>

    <main class="photo-page">
        <h1>{name}</h1>
        <div class="photo-grid">
{gallery}
        </div>
    </main>
</body>
</html>
"""


def main():
    listing = Path("photos.html")
    before, content = listing.read_text(encoding="utf-8").split(START, 1)
    _, after = content.split(END, 1)
    cards = []
    for album in sorted(Path("photos").glob("*"), key=lambda path: path.name.casefold()):
        if not album.is_dir() or album.name.startswith("."):
            continue
        images = sorted(
            (
                path for path in album.iterdir()
                if path.is_file() and not path.name.startswith(".")
                and path.suffix.lower() in IMAGE_SUFFIXES
            ),
            key=lambda path: path.name.casefold(),
        )
        if images:
            cards.append(album_card(album, images))
            (album / "index.html").write_text(album_page(album, images), encoding="utf-8")

    if cards:
        items = "\n".join(cards)
        content = f'        <div class="album-grid">\n{items}\n        </div>'
    else:
        content = '        <p class="photo-count">No albums yet.</p>'
    listing.write_text(f"{before}{START}\n{content}\n        {END}{after}", encoding="utf-8")


if __name__ == "__main__":
    main()
