import streamlit as st
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from pypdf import PdfReader

st.sidebar.title("Healthcare AI Project")
st.sidebar.write("Cloud + AI + Data Project")

from azure.storage.blob import BlobServiceClient


# Azure Connection

connection_string = "DefaultEndpointsProtocol=https;AccountName=healthcarestorage1;AccountKey=wkqH0ob2annknfSQHGkrE58tX6yUbMIPPjGah80088kmxnXxG+vU7e4gsZp4GrDK7/R7jmsz7+l1+ASt34cRFA==;EndpointSuffix=core.windows.net"

blob_service_client = BlobServiceClient.from_connection_string(
    connection_string
)

container_client = blob_service_client.get_container_client(
    "reports"
)


# Machine Learning Model

data = pd.read_csv("diabetes_data.csv")

X = data[["Age", "Sugar", "BP"]]

y = data["Risk"]

model = RandomForestClassifier()

model.fit(X, y)


# Streamlit Title

st.title("Healthcare AI Assistant")


# PDF Upload

uploaded_file = st.file_uploader(
    "Upload Medical Report",
    type=["pdf"]
)


if uploaded_file is not None:

    # Upload PDF to Azure

    container_client.upload_blob(
        name=uploaded_file.name,
        data=uploaded_file,
        overwrite=True
    )

    st.success("PDF Uploaded Successfully")

    # Read PDF

    uploaded_file.seek(0)

    reader = PdfReader(uploaded_file)

    text = ""

    for page in reader.pages:

        extracted_text = page.extract_text()

        if extracted_text:

            text += extracted_text

    # Display PDF Text

    st.subheader("PDF Content")

    st.write(text)


# Disease Prediction

st.subheader("Disease Risk Prediction")

age = st.number_input("Enter Age")

sugar = st.number_input("Enter Blood Sugar")

bp = st.number_input("Enter Blood Pressure")


if st.button("Predict Risk"):

    prediction = model.predict([[age, sugar, bp]])

    probability = model.predict_proba([[age, sugar, bp]])

    if prediction[0] == 1:

        st.error("High Diabetes Risk")

    else:

        st.success("Low Diabetes Risk")
        st.title("Healthcare AI Assistant")
        st.markdown("Upload medical reports and predict disease risk using AI.")
        st.write("Prediction Confidence:")

        st.write(probability)