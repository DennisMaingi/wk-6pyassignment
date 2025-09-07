import requests
import os
from urllib.parse import urlparse
import hashlib

FETCHED_DIR = "Fetched_Images"
VALID_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']

def print_welcome():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

def get_image_urls():
    print("Please enter one or more image URLs, separated by commas:")
    input_urls = input("> ")
    urls = [url.strip() for url in input_urls.split(",") if url.strip()]
    return urls

def sanitize_filename(url):
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    if not filename or '.' not in filename:
        filename = "downloaded_image.jpg"
    return filename

def hash_content(content):
    return hashlib.md5(content).hexdigest()

def is_duplicate(image_hash, existing_hashes):
    return image_hash in existing_hashes

def fetch_image(url, existing_hashes):
    try:
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # Respectful check: Only process if it's a real image
        content_type = response.headers.get('Content-Type', '')
        if not any(img_type in content_type for img_type in VALID_IMAGE_TYPES):
            print(f"✗ Skipped (not a valid image type): {url}")
            return None

        # Read content for hash checking
        content = response.content
        img_hash = hash_content(content)

        if is_duplicate(img_hash, existing_hashes):
            print(f"✗ Skipped (duplicate image): {url}")
            return None

        filename = sanitize_filename(url)
        filepath = os.path.join(FETCHED_DIR, filename)

        # Avoid overwriting files with same name but different content
        original_filepath = filepath
        count = 1
        while os.path.exists(filepath):
            filepath = os.path.join(FETCHED_DIR, f"{os.path.splitext(filename)[0]}_{count}{os.path.splitext(filename)[1]}")
            count += 1

        # Save the image
        with open(filepath, 'wb') as f:
            f.write(content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")
        return img_hash

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
    except Exception as e:
        print(f"✗ An error occurred with {url}: {e}")
    return None

def main():
    print_welcome()

    os.makedirs(FETCHED_DIR, exist_ok=True)

    urls = get_image_urls()
    if not urls:
        print("No URLs provided. Exiting.")
        return

    existing_hashes = set()

    for url in urls:
        img_hash = fetch_image(url, existing_hashes)
        if img_hash:
            existing_hashes.add(img_hash)

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
# librariez.py