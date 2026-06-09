from azure.storage.blob import BlobServiceClient

connection_string = "YOUR_CONNECTION_STRING"
blob_service_client = BlobServiceClient.from_connection_string(
    connection_string
)

container_client = blob_service_client.get_container_client(
    "reports"
)

file_path = r"D:\Healthcare_AI_Project\sample.pdf.pdf"

with open(file_path, "rb") as data:

    container_client.upload_blob(
        name="sample.pdf",
        data=data,
        overwrite=True
    )

print("PDF Uploaded Successfully")