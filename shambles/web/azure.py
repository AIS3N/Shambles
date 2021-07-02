from azure.storage.blob import BlobServiceClient, ContainerClient

class Azure:
    connect_str = "DefaultEndpointsProtocol=https;AccountName=shambles5881285788;AccountKey=f/0K/nk4RLP8BK8UbecKfmHVRkM1VkmBdSezLrBT1yve7m/6ItZZoc/caESk8dPgnz3l+bJ/9ZbkSMJo/o7zeQ==;EndpointSuffix=core.windows.net"
    blob_service_client = BlobServiceClient.from_connection_string(connect_str)
    container = ContainerClient.from_connection_string(conn_str=connect_str, container_name="azureml-blobstore-2891f0f9-cc7a-4a99-8ca2-d4f52200265d")

    def get_raw_images(self):
        raw_url_list = []
        blob_list = self.container.list_blobs(name_starts_with="UI/07-01-2021_024423_UTC/")
        for blob in blob_list:
            raw_url_list.append("https://shambles5881285788.blob.core.windows.net/azureml-blobstore-2891f0f9-cc7a-4a99-8ca2-d4f52200265d/" + blob.name)
        return raw_url_list

    def get_label_images(self):
        labeled_url_list = []
        blob_list = self.container.list_blobs(name_starts_with="UI/07-01-2021_025203_UTC/")
        for blob in blob_list:
            labeled_url_list.append("https://shambles5881285788.blob.core.windows.net/azureml-blobstore-2891f0f9-cc7a-4a99-8ca2-d4f52200265d/" + blob.name)
        return labeled_url_list

    def get_annoted_images(self):
        annoted_url_list = []
        blob_list = self.container.list_blobs(name_starts_with="UI/07-01-2021_025815_UTC/")
        for blob in blob_list:
            annoted_url_list.append("https://shambles5881285788.blob.core.windows.net/azureml-blobstore-2891f0f9-cc7a-4a99-8ca2-d4f52200265d/" + blob.name)
        return annoted_url_list