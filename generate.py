
from pathlib import Path
import json

IMAGE_DIR = Path("images")
GALLERY_FILE = Path("gallery.json")

EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp", ".gif"
}

# Load existing gallery to preserve manually edited titles
if GALLERY_FILE.is_file():
    with open(GALLERY_FILE, "r", encoding="utf-8") as file:
        try:
            old_gallery = json.load(file)
        except json.JSONDecodeError:
            old_gallery = {}
else:
    old_gallery = {}

# Build lookup of existing artwork titles using cover paths
existing_titles = {}

for artworks in old_gallery.values():
    for artwork in artworks:
        cover = artwork.get("cover")
        title = artwork.get("title")

        if cover and title:
            existing_titles[cover] = title

gallery = {}

for category_folder in sorted(IMAGE_DIR.iterdir()):

    if not category_folder.is_dir():
        continue

    category = category_folder.name
    artworks = []

    # Find all images directly inside the category folder
    covers = sorted(
        path for path in category_folder.iterdir()
        if path.is_file()
        and path.suffix.lower() in EXTENSIONS
    )

    for cover in covers:

        cover_path = str(cover).replace("\\", "/")

        # Look for a folder with the same name as the image
        project_folder = category_folder / cover.stem

        # Main artwork is always first
        images = [cover_path]

        # Automatically include accompanying images
        if project_folder.is_dir():

            details = sorted(
                path for path in project_folder.iterdir()
                if path.is_file()
                and path.suffix.lower() in EXTENSIONS
            )

            images.extend(
                str(path).replace("\\", "/")
                for path in details
            )

        # Preserve existing title or use image filename
        title = existing_titles.get(cover_path, cover.stem)

        artwork = {
            "title": title,
            "cover": cover_path,
            "images": images
        }

        # Optional project page
        project_page = project_folder / "index.html"

        if project_page.is_file():
            artwork["projectPage"] = str(
                project_page
            ).replace("\\", "/")

        artworks.append(artwork)

    gallery[category] = artworks

# Generate gallery.json
with open(GALLERY_FILE, "w", encoding="utf-8") as file:
    json.dump(gallery, file, indent=2)

print("\nGallery updated!\n")

for category, artworks in gallery.items():

    print(f"{category}: {len(artworks)} artworks")

    for artwork in artworks:
        print(
            f"  - {artwork['title']}: "
            f"{len(artwork['images'])} images"
        )
