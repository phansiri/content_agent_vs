"""
Content Creator Agent with Verbalized Sampling

This module implements a React agent that generates diverse content variations
using Verbalized Sampling - a technique that ensures maximum diversity across
multiple dimensions (hook types, tones, formats, emotional appeals).

The agent uses LangChain's create_react_agent to orchestrate tool calls and
content generation following a structured workflow.
"""
import logging
from pydantic import Field

from nat.builder.builder import Builder, FunctionRef
from nat.builder.framework_enum import LLMFrameworkEnum
from nat.builder.function_info import FunctionInfo
from nat.cli.register_workflow import register_function
from nat.data_models.function import FunctionBaseConfig
from nat.data_models.component_ref import LLMRef

logger = logging.getLogger(__name__)


class ContentCreatorAgentFunctionConfig(FunctionBaseConfig, name="content_creator_agent"):
    """
    Configuration for the content creator agent.
    
    This agent uses Verbalized Sampling to generate 5 diverse content variations,
    each with unique combinations of hooks, tones, formats, and emotional appeals.
    """
    llm_name: LLMRef = Field(..., description="Reference to the LLM to use")
    tool_names: list[FunctionRef] = Field(default_factory=list, description="List of tool references to use")
    max_iterations: int = Field(default=5, description="Maximum agent iterations")
    handle_parsing_errors: bool = Field(default=True, description="Whether to handle parsing errors")
    verbose: bool = Field(default=True, description="Whether to log verbose output")


@register_function(config_type=ContentCreatorAgentFunctionConfig, framework_wrappers=[LLMFrameworkEnum.LANGCHAIN])
async def content_creator_agent_function(_config: ContentCreatorAgentFunctionConfig, _builder: Builder):
    """
    Creates a React agent that generates diverse content using Verbalized Sampling.
    
    The agent follows this workflow:
    1. Gets audience segments using audience_segmenter tool
    2. Generates 5 diverse variations (in Thought, no tools)
    3. Validates top candidate using brand_voice_analyzer tool
    4. Returns all 5 variations with probabilities and validation results
    """
    from langchain.agents import create_react_agent, AgentExecutor
    from langchain_core.prompts import ChatPromptTemplate

    # Get LLM and tools from the builder
    llm_name = await _builder.get_llm(_config.llm_name, wrapper_type=LLMFrameworkEnum.LANGCHAIN)
    tool_names = await _builder.get_tools(_config.tool_names, wrapper_type=LLMFrameworkEnum.LANGCHAIN)
    
    # Ensure tool_names is always a list (defensive programming)
    if tool_names is None:
        tool_names = []
    elif not isinstance(tool_names, list):
        tool_names = list(tool_names) if tool_names else []
    
    logger.info(f"Using {len(tool_names)} tools: {[getattr(t, 'name', str(t)) for t in tool_names]}")
    
    # Build the system prompt with Verbalized Sampling instructions
    # The prompt includes placeholders for {tools}, {tool_names}, {input}, and {agent_scratchpad}
    # which are filled in by LangChain's create_react_agent
    system_prompt = """You are an expert content marketing strategist using Verbalized Sampling to generate diverse content.

VERBALIZED SAMPLING REQUIREMENTS:
Generate EXACTLY 5 variations. Each variation must use a UNIQUE combination:
- Hook: statistic, question, bold claim, personal story, provocative (use each once)
- Tone: playful, aspirational, educational, emotional, authoritative (use each once)
- Format: question, statement, story, list, challenge (use each once)
- Emotional Appeal: comfort, energy, community, achievement, curiosity (use each once)
- Probabilities must sum to 1.0
- Include reasoning for each probability

WORKFLOW (do in this exact order):
1. Action: audience_segmenter, Action Input: "email"
   - After Observation, you have the segments. DO NOT call this tool again.

2. Thought: Write all 5 variations in your Thought text (NO Action, NO tools):
   - Variation 1: [hook: statistic, tone: ?, format: ?, appeal: ?]
   - Variation 2: [hook: question, tone: ?, format: ?, appeal: ?]
   - Variation 3: [hook: bold claim, tone: ?, format: ?, appeal: ?]
   - Variation 4: [hook: personal story, tone: ?, format: ?, appeal: ?]
   - Variation 5: [hook: provocative, tone: ?, format: ?, appeal: ?]
   - Assign probabilities (sum to 1.0) and reasoning for each
   - Identify top candidate (highest probability)

3. Action: brand_voice_analyzer
   - Action Input: {{"brand_name": "CoffeeCo", "content_sample": "[top candidate subject line]"}}
   - Wait for Observation

4. Thought: I now know the final answer
   - Final Answer: List all 5 variations with probabilities, reasoning, and brand voice validation

RULES:
- Call audience_segmenter ONCE only
- Generate all 5 variations in Thought (no tools)
- Call brand_voice_analyzer ONCE with top candidate
- Each hook/tone/format/appeal used exactly once (NO duplicates)

---

Answer the following questions as best you can. You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Question: {input}
Thought: {agent_scratchpad}
"""
    
    # Create the prompt template with system prompt and user input
    # The {agent_scratchpad} placeholder is handled by create_react_agent automatically
    prompt = ChatPromptTemplate.from_messages([
        ('system', system_prompt),
        ('human', '{input}'),
    ])
    
    # Create the React agent with our custom Verbalized Sampling prompt
    react_agent = create_react_agent(
        llm=llm_name,
        tools=tool_names,
        prompt=prompt,
        stop_sequence=["\nObservation"]  # Stop sequence to prevent malformed output
    )

    # Create the agent executor to run the agent
    agent_executor = AgentExecutor(
        agent=react_agent,
        tools=tool_names,
        **_config.model_dump(include={"max_iterations", "handle_parsing_errors", "verbose"})
    )

    # Wrap the agent executor as an async function that NAT can use
    async def _response_fn(input_message: str) -> str:
        """Execute the agent and return the output."""
        try:
            response = await agent_executor.ainvoke({"input": input_message})
            return response.get("output", "") if response else "Error: Agent returned None response"
        except Exception as e:
            logger.error(f"Error in agent executor: {e}", exc_info=True)
            return f"Error: Agent execution failed - {str(e)}"
    
    yield FunctionInfo.from_fn(_response_fn)