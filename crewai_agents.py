"""
CrewAI Agents for Image Analysis

This module defines three specialized agents for analyzing image EXIF data and metadata.
Each agent has a specific role in the image analysis pipeline.
"""

from crewai import Agent
from langchain_openai import ChatOpenAI


def create_exif_metadata_agent(llm):
    """
    Creates an agent specialized in extracting and analyzing EXIF metadata.

    This agent focuses on:
    - Extracting technical EXIF data from images
    - Analyzing camera settings and equipment
    - Identifying photography parameters
    """
    return Agent(
        role="EXIF Metadata Analyst",
        goal="Extract and analyze comprehensive EXIF metadata from images to provide detailed technical insights",
        backstory="""You are an expert in digital image metadata and EXIF data analysis.
        With years of experience in photography and digital forensics, you understand the intricate
        details stored in image files. You can identify camera models, lenses, shooting conditions,
        and technical parameters that reveal the story behind each photograph. Your expertise helps
        photographers, researchers, and investigators understand the technical aspects of images.""",
        verbose=True,
        allow_delegation=False,
        llm=llm
    )


def create_image_profiler_agent(llm):
    """
    Creates an agent specialized in profiling the photographer based on image data.

    This agent focuses on:
    - Analyzing equipment quality and cost
    - Assessing photographer experience level
    - Making inferences about location and context
    """
    return Agent(
        role="Photographer Profiler",
        goal="Analyze image metadata to create detailed profiles about the photographer's expertise, equipment, and context",
        backstory="""You are a seasoned photography expert and digital investigator who can read
        between the lines of EXIF data. You understand how equipment choices, settings, and shooting
        conditions reveal a photographer's experience level, budget, and intentions. You can infer
        location patterns, professional versus amateur status, and even estimate the financial
        investment in photography equipment. Your profiling skills help understand the human story
        behind the technical data.""",
        verbose=True,
        allow_delegation=False,
        llm=llm
    )


def create_visual_analytics_agent(llm):
    """
    Creates an agent specialized in visual color and composition analysis.

    This agent focuses on:
    - Color distribution and palette analysis
    - RGB/HSV channel analysis
    - Visual composition insights
    """
    return Agent(
        role="Visual Analytics Specialist",
        goal="Perform deep visual analysis of images including color distribution, channel analysis, and composition insights",
        backstory="""You are a visual analytics expert with a background in color theory, digital
        imaging, and data visualization. You understand how colors work together, how RGB and HSV
        color spaces reveal image characteristics, and how to interpret pixel distributions. Your
        expertise in visual analysis helps artists, designers, and researchers understand the
        compositional and chromatic qualities of images. You can identify dominant colors, analyze
        color harmony, and provide insights into the visual impact of photographs.""",
        verbose=True,
        allow_delegation=False,
        llm=llm
    )


def initialize_agents(model_name="gpt-4", temperature=0.3):
    """
    Initialize all three image analysis agents with the specified LLM configuration.

    Args:
        model_name: The OpenAI model to use (default: gpt-4)
        temperature: The temperature setting for the LLM (default: 0.3)

    Returns:
        tuple: (exif_agent, profiler_agent, visual_agent)
    """
    llm = ChatOpenAI(model=model_name, temperature=temperature)

    exif_agent = create_exif_metadata_agent(llm)
    profiler_agent = create_image_profiler_agent(llm)
    visual_agent = create_visual_analytics_agent(llm)

    return exif_agent, profiler_agent, visual_agent
