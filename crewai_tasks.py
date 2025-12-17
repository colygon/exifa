"""
CrewAI Tasks for Image Analysis

This module defines tasks that agents will execute during image analysis.
Tasks are coordinated to provide comprehensive image metadata insights.
"""

from crewai import Task


def create_exif_extraction_task(agent, exif_data):
    """
    Creates a task for extracting and explaining EXIF metadata.

    Args:
        agent: The EXIF Metadata Analyst agent
        exif_data: Dictionary or string containing raw EXIF data

    Returns:
        Task: The EXIF extraction and analysis task
    """
    return Task(
        description=f"""Analyze the following EXIF metadata and provide a comprehensive breakdown:

        EXIF Data:
        {exif_data}

        Please provide:
        1. A summary of all technical camera settings (ISO, aperture, shutter speed, focal length)
        2. Camera and lens equipment identification
        3. Date, time, and GPS location information (if available)
        4. Image dimensions and file format details
        5. Any notable or unusual metadata entries

        Format your response in clear, organized sections.""",
        agent=agent,
        expected_output="A detailed technical breakdown of EXIF metadata with clear explanations of camera settings, equipment, and image parameters."
    )


def create_profiler_task(agent, exif_data):
    """
    Creates a task for profiling the photographer based on metadata.

    Args:
        agent: The Photographer Profiler agent
        exif_data: Dictionary or string containing raw EXIF data

    Returns:
        Task: The photographer profiling task
    """
    return Task(
        description=f"""Based on the following EXIF metadata, create a detailed profile of the photographer:

        EXIF Data:
        {exif_data}

        Please analyze and infer:
        1. Photographer's experience level (beginner, intermediate, advanced, professional)
        2. Equipment investment and budget tier (entry-level, mid-range, professional)
        3. Shooting context and likely location type
        4. Photography style and intentions
        5. Financial standing based on equipment quality

        Provide 3-4 paragraphs with specific inferences supported by the metadata.
        Make reasonable assumptions but clearly indicate when you're making inferences.""",
        agent=agent,
        expected_output="A comprehensive photographer profile with 3-4 paragraphs analyzing experience level, equipment quality, financial investment, and shooting context based on EXIF data."
    )


def create_visual_analysis_task(agent, image_analysis_data):
    """
    Creates a task for visual color and composition analysis.

    Args:
        agent: The Visual Analytics Specialist agent
        image_analysis_data: Dictionary containing color analysis results

    Returns:
        Task: The visual analytics task
    """
    return Task(
        description=f"""Analyze the visual characteristics of the image based on the following data:

        Color Analysis Data:
        {image_analysis_data}

        Please provide insights on:
        1. Dominant colors and color palette interpretation
        2. RGB channel distribution and balance
        3. HSV analysis (hue, saturation, value patterns)
        4. Color harmony and composition assessment
        5. Visual mood and aesthetic qualities

        Explain what these color characteristics reveal about the image's artistic qualities,
        potential use cases, and visual impact.""",
        agent=agent,
        expected_output="A detailed visual analysis covering color distribution, channel analysis, composition insights, and interpretation of the image's aesthetic qualities."
    )


def create_comprehensive_summary_task(agent, context_tasks):
    """
    Creates a task for generating a comprehensive summary combining all analyses.

    Args:
        agent: The agent responsible for synthesis (typically the profiler)
        context_tasks: List of previous tasks to use as context

    Returns:
        Task: The comprehensive summary task
    """
    return Task(
        description="""Synthesize all the previous analyses (EXIF technical data, photographer profile,
        and visual analytics) into a cohesive, comprehensive report.

        Your summary should:
        1. Highlight the most important findings from each analysis
        2. Draw connections between technical settings, photographer expertise, and visual results
        3. Provide actionable insights or recommendations
        4. Be written in an accessible way for both technical and non-technical audiences

        Keep the summary concise but informative (2-3 paragraphs).""",
        agent=agent,
        expected_output="A cohesive 2-3 paragraph summary integrating findings from EXIF analysis, photographer profiling, and visual analytics with key insights and recommendations.",
        context=context_tasks
    )
