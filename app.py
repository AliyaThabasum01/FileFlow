
import streamlit as st
import pandas as pd
import os
from datetime import datetime
from PIL import Image
import io

st.set_page_config(
    page_title="FileFlow",
    page_icon="📁",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}
[data-testid="stSidebar"] {
    background: #111827;
}
h1, h2, h3 {
    color: #f8fafc;
}
div[data-testid="stMetric"] {
    background: #151e32;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #26334d;
}
.stButton button {
    border-radius: 9px;
}
</style>
""", unsafe_allow_html=True)

if "files" not in st.session_state:
    st.session_state.files = []

if "file_data" not in st.session_state:
    st.session_state.file_data = {}

st.sidebar.title("📁 FileFlow")
st.sidebar.caption("Your personal file workspace")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Upload Files", "My Files", "File Analytics"]
)

files = st.session_state.files

def format_size(size):
    if size < 1024:
        return f"{size} B"
    if size < 1024**2:
        return f"{size/1024:.1f} KB"
    if size < 1024**3:
        return f"{size/1024**2:.2f} MB"
    return f"{size/1024**3:.2f} GB"

def total_size():
    return sum(item["size"] for item in files)

def file_icon(file_type):
    icons = {
        "Image": "🖼️",
        "PDF": "📕",
        "Document": "📝",
        "Spreadsheet": "📊",
        "Other": "📦"
    }
    return icons.get(file_type, "📄")

def categorize(filename):
    ext = filename.lower().split(".")[-1] if "." in filename else ""
    if ext in ["png", "jpg", "jpeg", "gif", "webp"]:
        return "Image"
    if ext == "pdf":
        return "PDF"
    if ext in ["doc", "docx", "txt"]:
        return "Document"
    if ext in ["csv", "xls", "xlsx"]:
        return "Spreadsheet"
    return "Other"

if page == "Dashboard":
    st.title("Welcome to FileFlow 👋")
    st.caption("A smarter way to manage your digital files.")

    a, b, c = st.columns(3)
    a.metric("Total Files", len(files))
    b.metric("Storage Used", format_size(total_size()))
    c.metric("File Categories", len(set(f["category"] for f in files)))

    st.divider()
    st.subheader("Recently Uploaded")

    if files:
        for item in reversed(files[-5:]):
            st.write(
                f"{file_icon(item['category'])} **{item['name']}**"
                f" · {item['category']} · {format_size(item['size'])}"
            )
    else:
        st.info("No files yet. Upload your first file to get started!")

    st.divider()
    st.subheader("Quick Actions")
    if st.button("📤 Go to Upload Files"):
        st.session_state.quick_upload = True
        st.rerun()

elif page == "Upload Files":
    st.title("📤 Upload Files")
    st.caption("Add documents, images and other files to your workspace.")

    uploaded_files = st.file_uploader(
        "Choose your files",
        accept_multiple_files=True,
        help="You can upload multiple files."
    )

    if uploaded_files:
        if st.button("Add Files to Workspace", type="primary"):
            added = 0
            for uploaded in uploaded_files:
                if any(f["name"] == uploaded.name for f in files):
                    continue

                data = uploaded.getvalue()
                category = categorize(uploaded.name)

                file_info = {
                    "id": f"{uploaded.name}_{datetime.now().timestamp()}",
                    "name": uploaded.name,
                    "category": category,
                    "size": len(data),
                    "uploaded": datetime.now().strftime("%d %b %Y, %I:%M %p")
                }

                st.session_state.files.append(file_info)
                st.session_state.file_data[file_info["id"]] = data
                added += 1

            st.success(f"{added} file(s) added successfully!")
            st.rerun()

elif page == "My Files":
    st.title("🗂️ My Files")
    st.caption("Search, filter, preview and manage your uploads.")

    if not files:
        st.info("Your workspace is empty. Upload some files first.")
    else:
        search = st.text_input("🔎 Search files by name")
        categories = ["All"] + sorted(set(f["category"] for f in files))
        category = st.selectbox("Filter by category", categories)

        filtered = [
            f for f in files
            if search.lower() in f["name"].lower()
            and (category == "All" or f["category"] == category)
        ]

        st.write(f"**{len(filtered)} file(s) found**")

        for item in filtered:
            with st.container(border=True):
                col1, col2, col3 = st.columns([4, 2, 2])

                col1.write(
                    f"{file_icon(item['category'])} **{item['name']}**"
                )
                col1.caption(
                    f"{item['category']} · {format_size(item['size'])}"
                )
                col2.caption(f"Uploaded: {item['uploaded']}")

                data = st.session_state.file_data.get(item["id"], b"")

                col3.download_button(
                    "⬇️ Download",
                    data=data,
                    file_name=item["name"],
                    key=f"download_{item['id']}"
                )

                if item["category"] == "Image" and data:
                    with st.expander("Preview image"):
                        try:
                            st.image(Image.open(io.BytesIO(data)), width=300)
                        except Exception:
                            st.warning("Unable to preview this image.")

                if st.button("🗑️ Delete", key=f"delete_{item['id']}"):
                    st.session_state.files = [
                        f for f in files if f["id"] != item["id"]
                    ]
                    st.session_state.file_data.pop(item["id"], None)
                    st.rerun()

elif page == "File Analytics":
    st.title("📊 File Analytics")
    st.caption("Understand your file collection.")

    if not files:
        st.info("Upload files to view your analytics.")
    else:
        df = pd.DataFrame(files)

        a, b = st.columns(2)
        a.metric("Total Files", len(df))
        b.metric("Total Storage", format_size(total_size()))

        st.subheader("Files by Category")
        category_counts = df["category"].value_counts()
        st.bar_chart(category_counts)

        st.subheader("Storage by Category")
        storage = df.groupby("category")["size"].sum()
        storage = storage / (1024 * 1024)
        st.bar_chart(storage)

        st.subheader("File Inventory")
        st.dataframe(
            df[["name", "category", "size", "uploaded"]],
            use_container_width=True
        )

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Export Inventory as CSV",
            data=csv,
            file_name="fileflow_inventory.csv",
            mime="text/csv"
        )

st.sidebar.divider()
st.sidebar.caption("FileFlow · Organize your digital world.")
