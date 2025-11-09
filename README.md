# Content Creator Agent with Verbalized Sampling

A content generation agent built with NVIDIA NeMo Agent Toolkit (NAT) that uses **Verbalized Sampling** to generate diverse, high-quality content variations. This agent generates 5 unique email subject lines, each with distinct combinations of hooks, tones, formats, and emotional appeals.

**Blog**: 

## What is Verbalized Sampling?

**Arxiv Article**: [https://arxiv.org/abs/2510.01171](https://arxiv.org/abs/2510.01171)

Verbalized Sampling is a technique that ensures maximum diversity in content generation by explicitly requiring unique combinations across multiple dimensions:

- **Hook Types**: statistic, question, bold claim, personal story, provocative
- **Tones**: playful, aspirational, educational, emotional, authoritative
- **Formats**: question, statement, story, list, challenge
- **Emotional Appeals**: comfort, energy, community, achievement, curiosity

Each of the 5 variations must use a unique combination, ensuring no repetition and maximum diversity. The agent also assigns probabilities to each variation (summing to 1.0) and provides reasoning for each choice.

## Architecture

The project consists of three main components:

### 1. Content Creator Agent (`agent/content_creator_agent.py`)
A React agent built with LangChain that orchestrates the content generation workflow:
- Uses `create_react_agent` for tool orchestration
- Implements a custom system prompt with Verbalized Sampling instructions
- Follows a structured workflow: audience segmentation → variation generation → brand voice validation

### 2. Tools (`tools/brand_voice_analyer.py`)
Two custom tools that the agent uses:

- **`audience_segmenter`**: Retrieves target audience segments for different campaign types (email, social, ads)
- **`brand_voice_analyzer`**: Validates content against brand guidelines and returns tone match scores

Both tools handle JSON string inputs and clean up any trailing text that agents sometimes append.

### 3. Configuration (`configs/config.yml`)
YAML configuration file that defines:
- LLM settings (Docker LLM endpoint)
- Tool references
- Workflow parameters (max iterations, verbose mode)

## Setup

### Prerequisites
- Python 3.11-3.13
- [uv](https://github.com/astral-sh/uv) package manager
- Docker (for running the LLM service)

### Installation

1. **Install dependencies**:
   ```bash
   uv sync

   ```

2. **Activate Virtual Env**
    ```bash
    source .venv/bin/activate
    ```

2. **Set up Docker LLM** (if not already running):
   ```bash
   # Ensure Docker is running and the LLM service is available at localhost:12434
   ```

3. **Verify installation**:
   ```bash
   nat eval --config_file configs/config.yml
   ```

## Usage

### Run the Agent

Generate 5 diverse email subject lines for a coffee subscription renewal campaign:

```bash
nat run --config_file configs/config.yml --input "Generate 5 email subject lines for coffee subscription renewal campaign"
```

### Example Output

The agent generates 5 variations like this:

```
1. **Variation 1**: [Hook: Statistic] "85% of subscribers renew when offered personalized blends. 🌟"  
   - Tone: Aspirational | Format: Statement | Appeal: Achievement  
   - Probability: 0.25 | Reasoning: High impact with data-driven persuasion, aligns with Loyal Customers' warm tone.  
2. **Variation 2**: [Hook: Question] "Tired of bland coffee? Try our 3-day free trial!"  
   - Tone: Playful | Format: Challenge | Appeal: Curiosity  
   - Probability: 0.20 | Reasoning: Engages Lapsed Users with urgency and playful tone.  
3. **Variation 3**: [Hook: Bold Claim] "Your perfect brew is here—no more guessing!"  
   - Tone: Authoritative | Format: Statement | Appeal: Community  
   - Probability: 0.15 | Reasoning: Strong for brand credibility but less tailored to segments.  
4. **Variation 4**: [Hook: Personal Story] "My morning ritual? A cup of CoffeeCo’s signature blend."  
   - Tone: Emotional | Format: Story | Appeal: Comfort  
   - Probability: 0.10 | Reasoning: Nostalgic but lower urgency for renewal.  
5. **Variation 5**: [Hook: Provocative] "Stop settling for mediocre coffee. Upgrade now."  
   - Tone: Educational | Format: Question | Appeal: Energy  
   - Probability: 0.30 | Reasoning: Directly challenges Lapsed Users with aspirational energy.  

**Brand Voice Validation**: The top candidate (Variation 5) was analyzed by CoffeeCo’s brand guidelines. It aligns with their "bold, energetic" voice, ensuring high engagement.
```

## Project Structure

```
content_agent_vs/
├── src/
│   └── content_agent_vs/
│       ├── agent/
│       │   └── content_creator_agent.py    # Main React agent
│       ├── tools/
│       │   └── brand_voice_analyer.py       # Custom tools
│       ├── configs/
│       │   └── config.yml                   # Configuration
│       └── register.py                       # Component registration
├── configs/
│   └── config.yml                           # Main config (symlink)
├── pyproject.toml                           # Project dependencies
└── README.md
```

## Key Features

- **Verbalized Sampling**: Ensures maximum diversity across 4 dimensions
- **React Agent Pattern**: Uses LangChain's ReAct framework for tool orchestration
- **Custom Tools**: Audience segmentation and brand voice validation
- **Probabilistic Output**: Each variation includes probability and reasoning
- **Brand Alignment**: Validates top candidate against brand guidelines

## Configuration

Edit `configs/config.yml` to customize:

- **LLM settings**: Change model, temperature, max_tokens
- **Tool selection**: Add or remove tools
- **Agent parameters**: Adjust max_iterations, verbose mode

## How It Works

1. **Agent receives input**: "Generate 5 email subject lines for coffee subscription renewal campaign"

2. **Audience Segmentation**: Agent calls `audience_segmenter` tool to get target segments (e.g., "Loyal Customers", "Lapsed Users")

3. **Variation Generation**: Agent generates 5 diverse variations in its Thought process, ensuring:
   - Each hook type used exactly once
   - Each tone used exactly once
   - Each format used exactly once
   - Each emotional appeal used exactly once
   - Probabilities sum to 1.0

4. **Brand Voice Validation**: Agent calls `brand_voice_analyzer` with the top candidate to validate brand alignment

5. **Final Output**: Agent returns all 5 variations with probabilities, reasoning, and validation results

## Development

### Code Structure

The code is designed for readability and maintainability:

- **Clear docstrings**: Each module and function has comprehensive documentation
- **Inline comments**: Complex logic is explained with comments
- **Type hints**: Functions include type annotations
- **Error handling**: Robust input cleaning and error messages

### Adding New Tools

To add a new tool:

1. Create a function in `tools/brand_voice_analyer.py` (or a new file)
2. Register it with `@register_function`
3. Add it to `config.yml` under `functions`
4. Add it to the workflow's `tool_names` list

### Customizing the Prompt

Edit the `system_prompt` in `agent/content_creator_agent.py` to modify:
- Verbalized Sampling requirements
- Workflow steps
- Output format

## Troubleshooting

### Agent Loops on Tool Calls
- Check that the prompt clearly states when to stop calling tools
- Verify tool inputs are being parsed correctly

### Output Truncation
- Increase `max_tokens` in `config.yml`
- Check Docker LLM service is running properly

### Tool Input Parsing Errors
- Tools include input cleaning for trailing text and quotes
- Check logs for specific parsing errors

## License

This project is part of a blog post demonstration. Feel free to use and modify as needed.

## Acknowledgments

Built with:
- [NVIDIA NeMo Agent Toolkit (NAT)](https://github.com/NVIDIA/NeMo-Agent-Toolkit)
- [LangChain](https://www.langchain.com/)
- Docker Model Runner (LLM Service) - _could_ be any just define it in `config.yml` uner llm
