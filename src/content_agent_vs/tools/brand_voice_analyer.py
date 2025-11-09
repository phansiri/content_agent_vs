"""
Brand Voice Analyzer and Audience Segmenter Tools

This module provides two tools for the content creator agent:
1. brand_voice_analyzer: Analyzes content against brand guidelines
2. audience_segmenter: Retrieves audience segments for different campaign types

Both tools are designed to work with LangChain agents and handle JSON string inputs
that may be wrapped in quotes or have trailing text appended by the agent.
"""
import logging
import json

from nat.builder.builder import Builder
from nat.builder.framework_enum import LLMFrameworkEnum
from nat.builder.function_info import FunctionInfo
from nat.cli.register_workflow import register_function
from nat.data_models.function import FunctionBaseConfig

logger = logging.getLogger(__name__)


class BrandVoiceAnalyzerFunctionConfig(FunctionBaseConfig, name="brand_voice_analyzer"):
    """Configuration for the brand voice analyzer tool."""
    pass


@register_function(config_type=BrandVoiceAnalyzerFunctionConfig, framework_wrappers=[LLMFrameworkEnum.LANGCHAIN])
async def brand_voice_analyzer_function(_config: BrandVoiceAnalyzerFunctionConfig, _builder: Builder):
    """
    Brand voice analyzer tool that validates content against brand guidelines.
    
    This tool accepts a JSON string with brand_name and content_sample,
    and returns a formatted analysis of how well the content matches the brand voice.
    """
    async def analyze_brand_voice(input_data: str) -> str:
        """
        Analyze content sample against brand guidelines.
        
        Args:
            input_data: JSON string like '{"brand_name": "CoffeeCo", "content_sample": "text"}'
        
        Returns:
            Formatted string with brand voice analysis results
        """
        # Clean input: agents sometimes append "Observ" or wrap JSON in quotes
        if isinstance(input_data, str):
            # Remove trailing text that might be appended by the agent
            input_data = input_data.split('\n')[0].split('Observ')[0].strip()
            # Remove outer quotes (single, double, or backticks)
            if (input_data.startswith("'") and input_data.endswith("'")) or \
               (input_data.startswith('"') and input_data.endswith('"')) or \
               (input_data.startswith('`') and input_data.endswith('`')):
                input_data = input_data[1:-1]
            try:
                params = json.loads(input_data)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON: {input_data[:100]}, error: {e}")
                return f"Error: Invalid JSON input. Expected format: {{\"brand_name\": \"...\", \"content_sample\": \"...\"}}"
        elif isinstance(input_data, dict):
            params = input_data
        else:
            return "Error: Invalid input type. Expected JSON string or dict."
        
        brand_name = params.get("brand_name", "unknown")

        # Simulate brand voice analysis
        # In production, this would query a brand guidelines database or use vector search
        return f"""Brand Voice Analysis for {brand_name}:
- Tone Match: 0.85
- Formality: conversational
- Emotional Appeal: inspiring, authentic
- Keyword Alignment: quality, sustainability, community"""

    yield FunctionInfo.from_fn(
        analyze_brand_voice, 
        description="Analyze content sample against brand guidelines. Input should be a JSON string like '{\"brand_name\": \"CoffeeCo\", \"content_sample\": \"text to analyze\"}'."
    )



class AudienceSegmenterConfig(FunctionBaseConfig, name="audience_segmenter"):
    """Configuration for the audience segmenter tool."""
    pass


@register_function(config_type=AudienceSegmenterConfig, framework_wrappers=[LLMFrameworkEnum.LANGCHAIN])
async def audience_segmenter_function(_config: AudienceSegmenterConfig, _builder: Builder):
    """
    Audience segmenter tool that retrieves target audience segments for campaign types.
    
    This tool accepts either a JSON string or plain string with the campaign type,
    and returns formatted audience segment information.
    """
    async def segment_audience(input_data: str) -> str:
        """
        Retrieve target audience segments for campaign type.
        
        Args:
            input_data: JSON string like '{"campaign_type": "email"}' or plain string like "email"
        
        Returns:
            Formatted string with audience segment definitions
        """
        # Parse input - handle both JSON string and plain string
        if isinstance(input_data, str):
            # Clean input: remove trailing text and quotes that agents sometimes append
            input_data = input_data.split('\n')[0].split('Observ')[0].split('observ')[0].strip()
            input_data = input_data.strip('"').strip("'")
            try:
                params = json.loads(input_data)
                campaign_type = params.get("campaign_type", input_data)
            except (json.JSONDecodeError, AttributeError):
                campaign_type = input_data
        elif isinstance(input_data, dict):
            campaign_type = input_data.get("campaign_type", "")
        else:
            campaign_type = str(input_data)
        
        # Normalize campaign type: lowercase and remove any remaining "observ" text
        campaign_type = campaign_type.strip().lower() if campaign_type else ""
        campaign_type = campaign_type.split('observ')[0].split('"observ')[0].split("'observ")[0].strip()
        
        # Hardcoded audience segments (in production, this would query a database)
        segments = {
            "social": [
                {"name": "Gen Z Coffee Enthusiasts", "tone": "playful", "format": "short-form"},
                {"name": "Remote Workers", "tone": "aspirational", "format": "benefit-driven"},
                {"name": "Sustainability Advocates", "tone": "educational", "format": "story"}
            ],
            "email": [
                {"name": "Loyal Customers", "tone": "warm", "format": "personalized"},
                {"name": "Lapsed Users", "tone": "incentive-focused", "format": "urgency"}
            ]
        }
        result = segments.get(campaign_type, [])
        
        # Format result as a readable string for LangChain
        if result:
            formatted = "\n".join([
                f"- {seg['name']}: tone={seg['tone']}, format={seg['format']}"
                for seg in result
            ])
            return f"Audience segments for {campaign_type}:\n{formatted}"
        else:
            return f"No segments found for campaign type: '{campaign_type}'. Available types: {list(segments.keys())}"

    yield FunctionInfo.from_fn(
        segment_audience, 
        description="Retrieve target audience segments for campaign type. Input should be a JSON string like '{\"campaign_type\": \"email\"}' or just the campaign type as a string. Valid campaign types: 'social', 'email', 'ads'."
    )
        