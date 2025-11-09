"""
Component Registration for NAT

This module registers all components (tools and agents) with the NeMo Agent Toolkit.
NAT uses this module to discover and load components when the workflow runs.

All components must be imported here to be available in the configuration file.
"""
# flake8: noqa

# Import tools
from content_agent_vs.tools.brand_voice_analyer import brand_voice_analyzer_function, audience_segmenter_function

# Import agents
from content_agent_vs.agent.content_creator_agent import content_creator_agent_function