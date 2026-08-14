import azure.functions as func
import logging
from PIL import Image
from io import BytesIO
from azure.storage.blob import BlobServiceClient
import os

app = func.FunctionApp()

@app.blob_trigger(
    arg_name="myblob",
    path="images/{name}",
    connection="azurefunctionhands123_STORAGE"
)
def ResizeImage(myblob: func.InputStream):
    logging.info(f"Processing blob: {myblob.name}")

    # Read the uploaded image
    image_data = myblob.read()

    # Open image with Pillow
    image = Image.open(BytesIO(image_data))

    # Resize while keeping aspect ratio
    image.thumbnail((300, 300))

    # Save resized image in memory
    output = BytesIO()

    image_format = image.format or "JPEG"
    image.save(output, format=image_format)

    output.seek(0)

    # Get Storage connection string
    connection_string = os.environ["azurefunctionhands123_STORAGE"]

    # Connect to Azure Blob Storage
    blob_service_client = BlobServiceClient.from_connection_string(
        connection_string
    )

    # Extract original file name
    filename = myblob.name.split("/")[-1]

    # Upload thumbnail
    blob_client = blob_service_client.get_blob_client(
        container="thumbnails",
        blob=filename
    )

    blob_client.upload_blob(
        output,
        overwrite=True
    )

    logging.info(
        f"Thumbnail created successfully: thumbnails/{filename}"
    )