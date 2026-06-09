from azure.storage.blob import BlobServiceClient

connection_string = "DefaultEndpointsProtocol=https;AccountName=healthcarestorage1;AccountKey=wkqH0ob2annknfSQHGkrE58tX6yUbMIPPjGah80088kmxnXxG+vU7e4gsZp4GrDK7/R7jmsz7+l1+ASt34cRFA==;EndpointSuffix=core.windows.net"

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