import streamlit as st
import tempfile
import json
import os

from image_tagger import analyze_image

st.set_page_config(
    page_title="AI Image Description & Auto Tagging",
    page_icon="🖼️",
    layout="wide"
)

st.title("🖼️ AI Image Description & Auto Tagging")
st.write("Upload an advertising image to generate AI-powered descriptions and tags.")

uploaded_file = st.file_uploader(
    "Upload an Image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file:

    col1, col2 = st.columns([1,1])

    with col1:
        st.image(uploaded_file, use_container_width=True)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        tmp.write(uploaded_file.read())
        image_path = tmp.name

    with st.spinner("Analyzing Image..."):

        result = analyze_image(image_path)

    os.remove(image_path)

    with col2:

        if result:

            st.success("Analysis Complete")

            st.subheader("📝 Alt Text")
            st.write(result["alt_text"])

            st.subheader("🏷️ Tags")
            st.write(", ".join(result["tags"]))

            st.subheader("🛡️ Brand Safety Score")
            st.metric("Score", result["brand_safety_score"])

            st.subheader("💡 Use Cases")

            for item in result["use_cases"]:
                st.write("•", item)

            st.download_button(
                "⬇ Download JSON",
                json.dumps(result, indent=4),
                file_name="image_analysis.json",
                mime="application/json"
            )

        else:
            st.error("Analysis Failed.")