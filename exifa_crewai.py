"""
Exifa.net - CrewAI Enhanced Version

This is the CrewAI-powered version of Exifa.net that uses multiple AI agents
to collaboratively analyze image EXIF data and metadata.

All code contributed to Exifa.net is © 2025 by Sahir Maharaj.
The content is licensed under the Creative Commons Attribution 4.0 International License.
This allows for sharing and adaptation, provided appropriate credit is given, and any changes made are indicated.

When using the code from Exifa.net, please credit as follows: "Code sourced from Exifa.net, authored by Sahir Maharaj, 2024."

For reporting bugs, requesting features, or further inquiries, please reach out to Sahir Maharaj at sahir@sahirmaharaj.com.

Connect with Sahir Maharaj on LinkedIn for updates and potential collaborations: https://www.linkedin.com/in/sahir-maharaj/

CrewAI Enhancement by Agent 20
"""

import streamlit as st
import os
import pdfplumber
from docx import Document
import pandas as pd
from io import BytesIO
import exifread
import requests
from PIL import Image
import numpy as np
import plotly.express as px
import matplotlib.colors as mcolors
import plotly.graph_objs as go
import streamlit.components.v1 as components
import random

# CrewAI imports
from crewai import Crew
from crewai_agents import initialize_agents
from crewai_tasks import (
    create_exif_extraction_task,
    create_profiler_task,
    create_visual_analysis_task,
    create_comprehensive_summary_task
)

config = {
    "toImageButtonOptions": {
        "format": "png",
        "filename": "custom_image",
        "height": 720,
        "width": 480,
        "scale": 6,
    }
}

icons = {
    "assistant": "https://raw.githubusercontent.com/sahirmaharaj/exifa/2f685de7dffb583f2b2a89cb8ee8bc27bf5b1a40/img/assistant-done.svg",
    "user": "https://raw.githubusercontent.com/sahirmaharaj/exifa/2f685de7dffb583f2b2a89cb8ee8bc27bf5b1a40/img/user-done.svg",
}

particles_js = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Particles.js</title>
  <style>
  #particles-js {
    position: fixed;
    width: 100vw;
    height: 100vh;
    top: 0;
    left: 0;
    z-index: -1;
  }
  .content {
    position: relative;
    z-index: 1;
    color: white;
  }

</style>
</head>
<body>
  <div id="particles-js"></div>
  <div class="content">
    <!-- Placeholder for Streamlit content -->
  </div>
  <script src="https://cdn.jsdelivr.net/particles.js/2.0.0/particles.min.js"></script>
  <script>
    particlesJS("particles-js", {
      "particles": {
        "number": {
          "value": 300,
          "density": {
            "enable": true,
            "value_area": 800
          }
        },
        "color": {
          "value": "#ffffff"
        },
        "shape": {
          "type": "circle",
          "stroke": {
            "width": 0,
            "color": "#000000"
          },
          "polygon": {
            "nb_sides": 5
          },
          "image": {
            "src": "img/github.svg",
            "width": 100,
            "height": 100
          }
        },
        "opacity": {
          "value": 0.5,
          "random": false,
          "anim": {
            "enable": false,
            "speed": 1,
            "opacity_min": 0.2,
            "sync": false
          }
        },
        "size": {
          "value": 2,
          "random": true,
          "anim": {
            "enable": false,
            "speed": 40,
            "size_min": 0.1,
            "sync": false
          }
        },
        "line_linked": {
          "enable": true,
          "distance": 100,
          "color": "#ffffff",
          "opacity": 0.22,
          "width": 1
        },
        "move": {
          "enable": true,
          "speed": 0.2,
          "direction": "none",
          "random": false,
          "straight": false,
          "out_mode": "out",
          "bounce": true,
          "attract": {
            "enable": false,
            "rotateX": 600,
            "rotateY": 1200
          }
        }
      },
      "interactivity": {
        "detect_on": "canvas",
        "events": {
          "onhover": {
            "enable": true,
            "mode": "grab"
          },
          "onclick": {
            "enable": true,
            "mode": "repulse"
          },
          "resize": true
        },
        "modes": {
          "grab": {
            "distance": 100,
            "line_linked": {
              "opacity": 1
            }
          },
          "bubble": {
            "distance": 400,
            "size": 2,
            "duration": 2,
            "opacity": 0.5,
            "speed": 1
          },
          "repulse": {
            "distance": 200,
            "duration": 0.4
          },
          "push": {
            "particles_nb": 2
          },
          "remove": {
            "particles_nb": 3
          }
        }
      },
      "retina_detect": true
    });
  </script>
</body>
</html>
"""

st.set_page_config(page_title="Exifa.net - CrewAI Enhanced", page_icon="✨", layout="wide")

welcome_messages = [
    "Hello! I'm Exifa CrewAI, powered by multiple AI agents working together to analyze your images. Upload an image to get started!",
    "Hi! I'm Exifa CrewAI Edition. My team of specialized agents will collaboratively analyze your image metadata. How can we help?",
    "Welcome! I'm Exifa with CrewAI enhancement. Three specialized agents are ready to provide comprehensive image analysis. What would you like to explore?",
]

message = random.choice(welcome_messages)

if "messages" not in st.session_state:
    st.session_state["messages"] = [{"role": "assistant", "content": message}]
if "exif_df" not in st.session_state:
    st.session_state["exif_df"] = pd.DataFrame()
if "url_exif_df" not in st.session_state:
    st.session_state["url_exif_df"] = pd.DataFrame()
if "show_expanders" not in st.session_state:
    st.session_state.show_expanders = True
if "reset_trigger" not in st.session_state:
    st.session_state.reset_trigger = False
if "uploaded_files" not in st.session_state:
    st.session_state["uploaded_files"] = None
if "image_url" not in st.session_state:
    st.session_state["image_url"] = ""
if "show_animation" not in st.session_state:
    st.session_state.show_animation = True


def clear_url():
    st.session_state["image_url"] = ""


def clear_files():
    st.session_state["uploaded_files"] = None
    st.session_state["file_uploader_key"] = not st.session_state.get(
        "file_uploader_key", False
    )


def download_image(data):
    st.download_button(
        label="⇩ Download Image",
        data=data,
        file_name="image_no_exif.jpg",
        mime="image/jpeg",
    )


def clear_chat_history():
    st.session_state.reset_trigger = not st.session_state.reset_trigger
    st.session_state.show_expanders = True
    st.session_state.show_animation = True
    st.session_state.messages = [{"role": "assistant", "content": message}]
    st.session_state["exif_df"] = pd.DataFrame()
    st.session_state["url_exif_df"] = pd.DataFrame()
    uploaded_files = ""

    if "uploaded_files" in st.session_state:
        del st.session_state["uploaded_files"]
    if "image_url" in st.session_state:
        st.session_state["image_url"] = ""
    st.cache_data.clear()

    st.success("Chat History Cleared!")


def clear_exif_data(image_input):
    if isinstance(image_input, BytesIO):
        image_input.seek(0)
        image = Image.open(image_input)
    elif isinstance(image_input, Image.Image):
        image = image_input
    else:
        raise ValueError("Unsupported image input type")
    data = list(image.getdata())
    image_without_exif = Image.new(image.mode, image.size)
    image_without_exif.putdata(data)

    buffered = BytesIO()
    image_without_exif.save(buffered, format="JPEG", quality=100, optimize=True)
    buffered.seek(0)
    return buffered.getvalue()


def analyze_with_crewai(exif_data_str, image_analysis_data):
    """
    Use CrewAI agents to analyze image data collaboratively.

    Args:
        exif_data_str: String containing EXIF metadata
        image_analysis_data: Dictionary with color analysis results

    Returns:
        str: Comprehensive analysis from all agents
    """
    try:
        # Get OpenAI API key
        openai_api_key = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY", "")

        if not openai_api_key:
            return "Please configure your OpenAI API key to use CrewAI analysis."

        os.environ["OPENAI_API_KEY"] = openai_api_key

        # Initialize agents
        exif_agent, profiler_agent, visual_agent = initialize_agents(
            model_name="gpt-4o-mini",
            temperature=0.3
        )

        # Create tasks
        exif_task = create_exif_extraction_task(exif_agent, exif_data_str)
        profiler_task = create_profiler_task(profiler_agent, exif_data_str)
        visual_task = create_visual_analysis_task(visual_agent, image_analysis_data)
        summary_task = create_comprehensive_summary_task(
            profiler_agent,
            [exif_task, profiler_task, visual_task]
        )

        # Create crew
        crew = Crew(
            agents=[exif_agent, profiler_agent, visual_agent],
            tasks=[exif_task, profiler_task, visual_task, summary_task],
            verbose=True
        )

        # Execute analysis
        with st.spinner("CrewAI agents are collaborating to analyze your image..."):
            result = crew.kickoff()

        return result

    except Exception as e:
        return f"CrewAI Analysis Error: {str(e)}\n\nPlease ensure you have set up your OPENAI_API_KEY."


with st.sidebar:
    image_url = "https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/Exifa.gif"

    st.markdown(
        f"""
        <div style='display: flex; align-items: center;'>
            <img src='{image_url}' style='width: 50px; height: 50px; margin-right: 30px;'>
            <h1 style='margin: 0;'>Exifa CrewAI</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.info("This version uses CrewAI with 3 specialized agents working together!")

    expander = st.expander("🗀 File Input")
    with expander:
        image_url_input = st.text_input(
            "Enter image URL for EXIF analysis:",
            key="image_url",
            on_change=clear_files,
            value=st.session_state.image_url,
        )

        file_uploader_key = "file_uploader_{}".format(
            st.session_state.get("file_uploader_key", False)
        )

        uploaded_files = st.file_uploader(
            "Upload local files:",
            type=["txt", "pdf", "docx", "csv", "jpg", "png", "jpeg"],
            key=file_uploader_key,
            on_change=clear_url,
            accept_multiple_files=True,
        )

        if uploaded_files is not None:
            st.session_state["uploaded_files"] = uploaded_files

    expander = st.expander("⚒ Model Configuration")
    with expander:
        if "OPENAI_API_KEY" in st.secrets:
            openai_api = st.secrets["OPENAI_API_KEY"]
        else:
            openai_api = st.text_input("Enter OpenAI API token:", type="password")
            if not openai_api:
                st.warning("Please enter your OpenAI API token for CrewAI.", icon="⚠️")
                st.markdown(
                    "**Don't have an API token?** Head over to [OpenAI](https://platform.openai.com/api-keys) to create one."
                )
        os.environ["OPENAI_API_KEY"] = openai_api

    if uploaded_files and not st.session_state["exif_df"].empty:
        with st.expander("🗏 EXIF Details"):
            st.dataframe(st.session_state["exif_df"])
    if image_url_input and not st.session_state["url_exif_df"].empty:
        with st.expander("🗏 EXIF Details"):
            st.dataframe(st.session_state["url_exif_df"])

    exif_data_str = ""
    image_analysis_data = {}

    if uploaded_files:
        for uploaded_file in uploaded_files:
            if uploaded_file.type in ["image/jpeg", "image/png", "image/jpg"]:
                import tempfile

                with tempfile.NamedTemporaryFile(delete=False) as temp:
                    temp.write(uploaded_file.read())
                    temp.flush()
                    temp.close()
                    with open(temp.name, "rb") as file:
                        tags = exifread.process_file(file)
                    exif_data = {}
                    for tag in tags.keys():
                        if tag not in [
                            "JPEGThumbnail",
                            "TIFFThumbnail",
                            "Filename",
                            "EXIF MakerNote",
                        ]:
                            exif_data[tag] = str(tags[tag])
                    df = pd.DataFrame(exif_data, index=[0])
                    df.insert(loc=0, column="Image Feature", value=["Value"] * len(df))
                    df = df.transpose()
                    df.columns = df.iloc[0]
                    df = df.iloc[1:]

                    st.session_state["exif_df"] = df

                    exif_data_str = "\n".join(
                        [
                            f"{tag}: {tags[tag]}"
                            for tag in tags.keys()
                            if tag
                            not in (
                                "JPEGThumbnail",
                                "TIFFThumbnail",
                                "Filename",
                                "EXIF MakerNote",
                            )
                        ]
                    )
                    os.unlink(temp.name)

                    # Load image for color analysis
                    uploaded_file.seek(0)
                    image = Image.open(uploaded_file)
                    image_array = np.array(image)

                    # Basic color analysis
                    image_analysis_data = {
                        "dimensions": f"{image.width}x{image.height}",
                        "mode": image.mode,
                        "mean_rgb": np.mean(image_array, axis=(0, 1)).tolist() if len(image_array.shape) == 3 else "N/A",
                        "dominant_colors": "Analysis pending - see visualizations below"
                    }

    if image_url_input:
        try:
            response = requests.head(image_url_input)
            if response.headers.get("Content-Type") in [
                "image/jpeg",
                "image/png",
                "image/jpg",
            ]:
                response = requests.get(image_url_input)
                response.raise_for_status()
                image_data = BytesIO(response.content)
                image = Image.open(image_data)
                image.load()

                tags = exifread.process_file(image_data)

                exif_data = {}
                for tag in tags.keys():
                    if tag not in [
                        "JPEGThumbnail",
                        "TIFFThumbnail",
                        "Filename",
                        "EXIF MakerNote",
                    ]:
                        exif_data[tag] = str(tags[tag])
                df = pd.DataFrame(exif_data, index=[0])
                df.insert(loc=0, column="Image Feature", value=["Value"] * len(df))
                df = df.transpose()
                df.columns = df.iloc[0]
                df = df.iloc[1:]

                st.session_state["url_exif_df"] = df

                exif_data_str = "\n".join(
                    [
                        f"{tag}: {tags[tag]}"
                        for tag in tags.keys()
                        if tag
                        not in (
                            "JPEGThumbnail",
                            "TIFFThumbnail",
                            "Filename",
                            "EXIF MakerNote",
                        )
                    ]
                )

                # Load image for color analysis
                image_array = np.array(image)
                image_analysis_data = {
                    "dimensions": f"{image.width}x{image.height}",
                    "mode": image.mode,
                    "mean_rgb": np.mean(image_array, axis=(0, 1)).tolist() if len(image_array.shape) == 3 else "N/A",
                    "dominant_colors": "Analysis pending - see visualizations below"
                }

        except requests.RequestException:
            pass

        def load_image(file):
            if isinstance(file, str):
                response = requests.get(file)
                response.raise_for_status()
                return Image.open(BytesIO(response.content))
            elif isinstance(file, bytes):
                return Image.open(BytesIO(file))
            else:
                return Image.open(file)

        uploaded_file = image

        with st.expander("⛆ RGB Channel"):
            def get_channel_image(image, channels):
                data = np.array(image)
                channel_data = np.zeros_like(data)
                for channel in channels:
                    channel_data[:, :, channel] = data[:, :, channel]
                return Image.fromarray(channel_data)

            channels = st.multiselect(
                "Select channels:",
                ["Red", "Green", "Blue"],
                default=["Red", "Green", "Blue"],
            )

            if channels:
                channel_indices = [
                    0 if channel == "Red" else 1 if channel == "Green" else 2
                    for channel in channels
                ]
                combined_image = get_channel_image(image, channel_indices)
                st.image(combined_image, use_column_width=True)
            else:
                st.image(image, use_column_width=True)

        with st.expander("〽 HSV Distribution"):
            def get_hsv_histogram(image):
                hsv_image = image.convert("HSV")
                data = np.array(hsv_image)
                hue_hist, _ = np.histogram(data[:, :, 0], bins=256, range=(0, 256))
                saturation_hist, _ = np.histogram(
                    data[:, :, 1], bins=256, range=(0, 256)
                )
                value_hist, _ = np.histogram(data[:, :, 2], bins=256, range=(0, 256))
                histogram_df = pd.DataFrame(
                    {
                        "Hue": hue_hist,
                        "Saturation": saturation_hist,
                        "Value": value_hist,
                    }
                )
                return histogram_df

            hsv_histogram_df = get_hsv_histogram(image)
            st.line_chart(hsv_histogram_df)

        with st.expander("☄ Color Distribution"):
            if image_url_input:
                image = load_image(image_url_input)
                if image:
                    def color_distribution_sunburst(data):
                        data = np.array(data)
                        red, green, blue = data[:, :, 0], data[:, :, 1], data[:, :, 2]
                        color_intensity = {"color": [], "intensity": [], "count": []}
                        for name, channel in zip(
                            ["Red", "Green", "Blue"], [red, green, blue]
                        ):
                            unique, counts = np.unique(channel, return_counts=True)
                            color_intensity["color"].extend([name] * len(unique))
                            color_intensity["intensity"].extend(unique)
                            color_intensity["count"].extend(counts)
                        df = pd.DataFrame(color_intensity)
                        fig = px.sunburst(
                            df,
                            path=["color", "intensity"],
                            values="count",
                            color="color",
                            color_discrete_map={
                                "Red": "#ff6666",
                                "Green": "#85e085",
                                "Blue": "#6666ff",
                            },
                        )
                        return fig

                    fig = color_distribution_sunburst(image)
                    st.plotly_chart(fig, use_container_width=True)

        with st.expander("🕸 3D Color Space"):
            def plot_3d_color_space(data, skip_factor):
                sample = data[::skip_factor, ::skip_factor].reshape(-1, 3)
                trace = go.Scatter3d(
                    x=sample[:, 0],
                    y=sample[:, 1],
                    z=sample[:, 2],
                    mode="markers",
                    marker=dict(
                        size=5,
                        color=["rgb({},{},{})".format(r, g, b) for r, g, b in sample],
                        opacity=0.8,
                    ),
                )
                layout = go.Layout(
                    scene=dict(
                        xaxis=dict(title="Red"),
                        yaxis=dict(title="Green"),
                        zaxis=dict(title="Blue"),
                        camera=dict(eye=dict(x=1.25, y=1.25, z=1.25)),
                    ),
                    margin=dict(l=0, r=0, b=0, t=30),
                )
                fig = go.Figure(data=[trace], layout=layout)
                return fig

            skip_factor = 8
            if isinstance(uploaded_file, Image.Image):
                data = np.array(uploaded_file)
            else:
                data = np.array(Image.open(uploaded_file))
            fig = plot_3d_color_space(data, skip_factor)
            st.plotly_chart(fig, use_container_width=True, config=config)

        with st.expander("‏𖦹 Pixel Density Polar"):
            def pixel_density_polar_plot(image):
                image_data = np.array(image)
                hsv_data = mcolors.rgb_to_hsv(image_data / 255.0)
                hue = hsv_data[:, :, 0].flatten()
                hist, bins = np.histogram(hue, bins=360, range=(0, 1))
                theta = np.linspace(0, 360, len(hist), endpoint=False)
                fig = px.bar_polar(
                    r=hist,
                    theta=theta,
                    template="seaborn",
                    color_discrete_sequence=["red"],
                )
                fig.update_traces(marker=dict(line=dict(color="red", width=1)))
                fig.update_layout()
                return fig

            if uploaded_file is not None:
                if isinstance(uploaded_file, Image.Image):
                    image = uploaded_file
                else:
                    image = Image.open(uploaded_file)
                fig = pixel_density_polar_plot(image)
                st.plotly_chart(fig, use_container_width=True, config=config)

        with st.expander("ᨒ 3D Surface (Color Intensities)"):
            def surface_plot_image_intensity(data):
                intensity = np.mean(data, axis=2)
                sample_size = int(intensity.shape[0] * 0.35)
                intensity_sample = intensity[:sample_size, :sample_size]
                fig = go.Figure(
                    data=[go.Surface(z=intensity_sample, colorscale="Viridis")]
                )
                fig.update_layout(autosize=True)
                return fig

            if isinstance(uploaded_file, Image.Image):
                data = np.array(uploaded_file)
            else:
                data = np.array(Image.open(uploaded_file))
            fig = surface_plot_image_intensity(data)
            st.plotly_chart(fig, use_container_width=True, config=config)

        with st.expander("🖌 Color Palette"):
            def extract_color_palette(image, num_colors=6):
                image = image.resize((100, 100))
                result = image.quantize(colors=num_colors)
                palette = result.getpalette()
                color_counts = result.getcolors()
                colors = [palette[i * 3 : (i + 1) * 3] for i in range(num_colors)]
                counts = [
                    count
                    for count, _ in sorted(
                        color_counts, reverse=True, key=lambda x: x[0]
                    )
                ]
                return colors, counts

            def plot_color_palette(colors, counts):
                fig = go.Figure()
                for i, (color, count) in enumerate(zip(colors, counts)):
                    hex_color = "#%02x%02x%02x" % tuple(color)
                    fig.add_trace(
                        go.Bar(
                            x=[1],
                            y=[hex_color],
                            orientation="h",
                            marker=dict(color=hex_color),
                            hoverinfo="text",
                            hovertext=f"<b>HEX:</b> {hex_color}<br><b>Count:</b> {count}",
                            name="",
                        )
                    )
                fig.update_layout(
                    xaxis=dict(showticklabels=False),
                    yaxis=dict(showticklabels=True),
                    showlegend=False,
                    template="plotly_dark",
                    height=400,
                )
                return fig

            num_colors = st.slider("Number of Colors", 2, 10, 6)
            if isinstance(uploaded_file, Image.Image):
                image = uploaded_file.convert("RGB")
            else:
                image = Image.open(uploaded_file).convert("RGB")
            colors, counts = extract_color_palette(image, num_colors)
            fig = plot_color_palette(colors, counts)
            st.plotly_chart(fig, use_container_width=True, config=config)

        if uploaded_file is not None:
            col1, col2 = st.columns(2)
            clean_img = clear_exif_data(image)
            with col1:
                st.button("🗑 Clear Chat History", on_click=clear_chat_history)
            with col2:
                download_image(clean_img)
        st.session_state.reset_trigger = True

    if st.session_state.show_expanders:
        if uploaded_files and not st.session_state["exif_df"].empty:
            for uploaded_file in uploaded_files:
                if uploaded_file.type in ["image/jpeg", "image/png", "image/jpg"]:
                    def load_image(image_file):
                        return Image.open(image_file)

                    image = load_image(uploaded_file)

            with st.expander("⛆ RGB Channel"):
                def get_channel_image(image, channels):
                    data = np.array(image)
                    channel_data = np.zeros_like(data)
                    for channel in channels:
                        channel_data[:, :, channel] = data[:, :, channel]
                    return Image.fromarray(channel_data)

                channels = st.multiselect(
                    "Select channels:",
                    ["Red", "Green", "Blue"],
                    default=["Red", "Green", "Blue"],
                    key="rgb_channels_uploaded"
                )

                if channels:
                    channel_indices = [
                        0 if channel == "Red" else 1 if channel == "Green" else 2
                        for channel in channels
                    ]
                    combined_image = get_channel_image(image, channel_indices)
                    st.image(combined_image, use_column_width=True)
                else:
                    st.image(image, use_column_width=True)

            with st.expander("〽 HSV Distribution"):
                def get_hsv_histogram(image):
                    hsv_image = image.convert("HSV")
                    data = np.array(hsv_image)
                    hue_hist, _ = np.histogram(data[:, :, 0], bins=256, range=(0, 256))
                    saturation_hist, _ = np.histogram(
                        data[:, :, 1], bins=256, range=(0, 256)
                    )
                    value_hist, _ = np.histogram(
                        data[:, :, 2], bins=256, range=(0, 256)
                    )
                    histogram_df = pd.DataFrame(
                        {
                            "Hue": hue_hist,
                            "Saturation": saturation_hist,
                            "Value": value_hist,
                        }
                    )
                    return histogram_df

                hsv_histogram_df = get_hsv_histogram(image)
                st.line_chart(hsv_histogram_df)

            with st.expander("☄ Color Distribution"):
                def color_distribution_sunburst(data):
                    data = np.array(data)
                    red, green, blue = data[:, :, 0], data[:, :, 1], data[:, :, 2]
                    color_intensity = {"color": [], "intensity": [], "count": []}
                    for name, channel in zip(
                        ["Red", "Green", "Blue"], [red, green, blue]
                    ):
                        unique, counts = np.unique(channel, return_counts=True)
                        color_intensity["color"].extend([name] * len(unique))
                        color_intensity["intensity"].extend(unique)
                        color_intensity["count"].extend(counts)
                    df = pd.DataFrame(color_intensity)
                    fig = px.sunburst(
                        df,
                        path=["color", "intensity"],
                        values="count",
                        color="color",
                        color_discrete_map={
                            "Red": "#ff6666",
                            "Green": "#85e085",
                            "Blue": "#6666ff",
                        },
                    )
                    return fig

                image = load_image(uploaded_file)
                fig = color_distribution_sunburst(image)
                st.plotly_chart(fig, use_container_width=True, config=config)

            with st.expander("🕸 3D Color Space"):
                def plot_3d_color_space(data, skip_factor):
                    sample = data[::skip_factor, ::skip_factor].reshape(-1, 3)
                    trace = go.Scatter3d(
                        x=sample[:, 0],
                        y=sample[:, 1],
                        z=sample[:, 2],
                        mode="markers",
                        marker=dict(
                            size=5,
                            color=[
                                "rgb({},{},{})".format(r, g, b) for r, g, b in sample
                            ],
                            opacity=0.8,
                        ),
                    )
                    layout = go.Layout(
                        scene=dict(
                            xaxis=dict(title="Red"),
                            yaxis=dict(title="Green"),
                            zaxis=dict(title="Blue"),
                            camera=dict(eye=dict(x=1.25, y=1.25, z=1.25)),
                        ),
                        margin=dict(l=0, r=0, b=0, t=30),
                    )
                    fig = go.Figure(data=[trace], layout=layout)
                    return fig

                skip_factor = 8
                data = np.array(Image.open(uploaded_file))
                fig = plot_3d_color_space(data, skip_factor)
                st.plotly_chart(fig, use_container_width=True, config=config)

            with st.expander("𖦹 Pixel Density Polar"):
                def pixel_density_polar_plot(data):
                    image_data = np.array(Image.open(data))
                    hsv_data = mcolors.rgb_to_hsv(image_data / 255.0)
                    hue = hsv_data[:, :, 0].flatten()
                    hist, bins = np.histogram(hue, bins=360, range=(0, 1))
                    theta = np.linspace(0, 360, len(hist), endpoint=False)
                    fig = px.bar_polar(
                        r=hist,
                        theta=theta,
                        template="seaborn",
                        color_discrete_sequence=["red"],
                    )
                    fig.update_traces(marker=dict(line=dict(color="red", width=1)))
                    fig.update_layout()
                    return fig

                if uploaded_file is not None:
                    fig = pixel_density_polar_plot(uploaded_file)
                    st.plotly_chart(fig, use_container_width=True, config=config)

            with st.expander("ᨒ 3D Surface (Color Intensities)"):
                def surface_plot_image_intensity(data):
                    intensity = np.mean(data, axis=2)
                    sample_size = int(intensity.shape[0] * 0.35)
                    intensity_sample = intensity[:sample_size, :sample_size]
                    fig = go.Figure(
                        data=[go.Surface(z=intensity_sample, colorscale="Viridis")]
                    )
                    fig.update_layout(autosize=True)
                    return fig

                data = np.array(Image.open(uploaded_file))
                fig = surface_plot_image_intensity(data)
                st.plotly_chart(fig, use_container_width=True, config=config)

            with st.expander("🖌 Color Palette"):
                def extract_color_palette(image, num_colors=6):
                    image = image.resize((100, 100))
                    result = image.quantize(colors=num_colors)
                    palette = result.getpalette()
                    color_counts = result.getcolors()
                    colors = [palette[i * 3 : (i + 1) * 3] for i in range(num_colors)]
                    counts = [
                        count
                        for count, _ in sorted(
                            color_counts, reverse=True, key=lambda x: x[0]
                        )
                    ]
                    return colors, counts

                def plot_color_palette(colors, counts):
                    fig = go.Figure()
                    for i, (color, count) in enumerate(zip(colors, counts)):
                        hex_color = "#%02x%02x%02x" % tuple(color)
                        fig.add_trace(
                            go.Bar(
                                x=[1],
                                y=[hex_color],
                                orientation="h",
                                marker=dict(color=hex_color),
                                hoverinfo="text",
                                hovertext=f"<b>HEX:</b> {hex_color}<br><b>Count:</b> {count}",
                                name="",
                            )
                        )
                    fig.update_layout(
                        xaxis=dict(showticklabels=False),
                        yaxis=dict(showticklabels=True),
                        showlegend=False,
                        template="plotly_dark",
                        height=400,
                    )
                    return fig

                num_colors = st.slider("Number of Colors", 2, 10, 6, key="palette_slider_uploaded")
                image = Image.open(uploaded_file).convert("RGB")
                colors, counts = extract_color_palette(image, num_colors)
                fig = plot_color_palette(colors, counts)
                st.plotly_chart(fig, use_container_width=True, config=config)

            st.session_state.reset_trigger = True

            col1, col2 = st.columns(2)
            with col1:
                st.button("🗑 Clear Chat History", on_click=clear_chat_history, key="clear_uploaded")
            with col2:
                clear = clear_exif_data(image)
                download_image(clear)


dialog_decorator = getattr(st, "dialog", None) or getattr(st, "experimental_dialog", None)
if dialog_decorator is None:
    raise RuntimeError("Neither st.dialog nor st.experimental_dialog is available in this Streamlit version.")

@dialog_decorator("How to use Exifa.net", width=1920)
def show_video(_item=None):
    video_url = "https://www.youtube.com/watch?v=CS7rkWu7LNY"
    st.video(video_url, loop=False, autoplay=True, muted=False)

for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar=icons[message["role"]]):
        st.write(message["content"])
        if message == st.session_state["messages"][0]:
            if st.button("How can I use Exifa?"):
                show_video("")

st.sidebar.caption(
    "Built by [Sahir Maharaj](https://www.linkedin.com/in/sahir-maharaj/). CrewAI Enhanced by Agent 20."
)

linkedin = "https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/linkedin.gif"
topmate = "https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/topmate.gif"
email = "https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/email.gif"
newsletter = "https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/newsletter.gif"
share = "https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/share.gif"
uptime = "https://uptime.betterstack.com/status-badges/v1/monitor/196o6.svg"

st.sidebar.caption(
    f"""
        <div style='display: flex; align-items: center;'>
            <a href = 'https://www.linkedin.com/in/sahir-maharaj/'><img src='{linkedin}' style='width: 35px; height: 35px; margin-right: 25px;'></a>
            <a href = 'https://topmate.io/sahirmaharaj/362667'><img src='{topmate}' style='width: 32px; height: 32px; margin-right: 25px;'></a>
            <a href = 'mailto:sahir@sahirmaharaj.com'><img src='{email}' style='width: 28px; height: 28px; margin-right: 25px;'></a>
            <a href = 'https://www.linkedin.com/build-relation/newsletter-follow?entityUrn=7163516439096733696'><img src='{newsletter}' style='width: 28px; height: 28px; margin-right: 25px;'></a>
            <a href = 'https://www.kaggle.com/sahirmaharajj'><img src='{share}' style='width: 28px; height: 28px; margin-right: 25px;'></a>
        </div>
        <br>
        <a href = 'https://exifa.betteruptime.com/'><img src='{uptime}'></a>
        """,
    unsafe_allow_html=True,
)

# CrewAI Analysis Section
if prompt := st.chat_input(disabled=not os.getenv("OPENAI_API_KEY")):
    st.session_state.show_animation = False
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar=icons["user"]):
        st.write(prompt)

if st.session_state.messages[-1]["role"] != "assistant":
    st.session_state.show_animation = False

    with st.chat_message("assistant", avatar=icons["assistant"]):
        # Use CrewAI for analysis if we have EXIF data
        if exif_data_str and image_analysis_data:
            response = analyze_with_crewai(exif_data_str, image_analysis_data)
            st.write(response)
            message = {"role": "assistant", "content": str(response)}
        else:
            message = {"role": "assistant", "content": "Please upload an image file to begin analysis with CrewAI agents!"}
            st.write(message["content"])

        st.session_state.messages.append(message)

if "has_snowed" not in st.session_state:
    st.snow()
    st.session_state["has_snowed"] = True

if st.session_state.show_animation:
    components.html(particles_js, height=370, scrolling=False)
