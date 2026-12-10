from django.shortcuts import render
from PIL import UnidentifiedImageError
from .utils import extract_image_metadata


def upload_image(request):
    metadata = None
    error = None

    if request.method == "POST" and request.FILES.get("image"):
        uploaded_file = request.FILES["image"]
        try:
            metadata = extract_image_metadata(uploaded_file)
        except UnidentifiedImageError:
            error = "The uploaded file is not a valid image."
        except Exception as e:
            error = f"An error occurred while reading the image: {e}"
    elif request.method == "POST":
        error = "Please select an image file before uploading."

    return render(
        request,
        "extractor/upload.html",
        {"metadata": metadata, "error": error},
    )