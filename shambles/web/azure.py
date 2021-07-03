from azure.storage.blob import BlobServiceClient, ContainerClient
import cv2

class Azure:
    #Authentification
    connect_str = "DefaultEndpointsProtocol=https;AccountName=shambles5881285788;AccountKey=f/0K/nk4RLP8BK8UbecKfmHVRkM1VkmBdSezLrBT1yve7m/6ItZZoc/caESk8dPgnz3l+bJ/9ZbkSMJo/o7zeQ==;EndpointSuffix=core.windows.net"
    container_name = "azureml-blobstore-2891f0f9-cc7a-4a99-8ca2-d4f52200265d"
    container = ContainerClient.from_connection_string(conn_str=connect_str, container_name=container_name)
    
    #containers 
    raw_path = "raw/"
    labeled_path = "labeled/"
    annoted_path = "annotated/"

    # Function to return raw images from azure
    def get_raw_images(self):
        raw_list = []
        blob_list = self.container.list_blobs(name_starts_with=self.raw_path)
        for blob in blob_list:
            blob_url = self.container.get_blob_client(blob=blob).url
            obj = {
                'name': blob.name,
                'url': blob_url
            }
            raw_list.append(obj)
        return raw_list

    # Function to return labelled images from azure
    def get_label_images(self):
        labeled_list = []
        blob_list = self.container.list_blobs(name_starts_with=self.labeled_path)
        for blob in blob_list:
            blob_url = self.container.get_blob_client(blob=blob).url
            obj = {
                'name': blob.name,
                'url': blob_url
            }
            labeled_list.append(obj)
        return labeled_list

    # Function to return labelled and annoted images from azure
    def get_annoted_images(self):
        annoted_list = []
        blob_list = self.container.list_blobs(name_starts_with=self.annoted_path)
        for blob in blob_list:
            blob_url = self.container.get_blob_client(blob=blob).url
            obj = {
                'name': blob.name,
                'url': blob_url
            }
            annoted_list.append(obj)
        return annoted_list

    # Send image to label container
    def add_to_raw(self, img_url, img_name):
        self.container.upload_blob(name=self.raw_path+img_name, data=open(img_url, 'rb').read())

    # Send image to label container
    def add_to_label(self, blob_name):
        blob_url = self.container.get_blob_client(blob=blob_name).url
        blob = self.container.get_blob_client(blob=blob_name.replace(self.raw_path, self.labeled_path))
        blob.upload_blob_from_url(blob_url)
        self.container.delete_blob(blob_name)
    
    # Send image to label container
    def add_to_annoted(self, xml_path, blob_name):
        xml_name = xml_path.split("/")[-1]
        blob_url = self.container.get_blob_client(blob=blob_name).url
        blob = self.container.get_blob_client(blob=blob_name.replace(self.labeled_path, self.annoted_path))
        blob.upload_blob_from_url(blob_url)
        self.container.upload_blob(name=self.annoted_path+xml_name, data=open(xml_path, 'rb').read())
        self.container.delete_blob(blob_name)