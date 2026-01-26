# agent-tutorial Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-01-24

## Active Technologies
- Python 3.10+ (Colab default) - inherited from 001-icu-handoff-agents + transformers, bitsandbytes, torch, accelerate, pandas (existing) + no new dependencies (002-hierarchical-output-format)
- In-memory DataFrames (no persistent storage) - inherited (002-hierarchical-output-format)
- Python 3.10+ (Colab default) + langgraph, langchain-core, transformers, bitsandbytes, torch, accelerate, pandas, openpyxl (003-langgraph-agent-upload)
- In-memory DataFrames, Colab filesystem (no persistent storage) (003-langgraph-agent-upload)
- Python 3.10+ (Google Colab default) + transformers, bitsandbytes, torch, accelerate, pandas, langgraph (004-fix-model-config)

- Python 3.10+ (Colab default) + transformers, bitsandbytes, torch, accelerate, pandas (001-icu-handoff-agents)

## Project Structure

```text
src/
tests/
```

## Commands

cd src [ONLY COMMANDS FOR ACTIVE TECHNOLOGIES][ONLY COMMANDS FOR ACTIVE TECHNOLOGIES] pytest [ONLY COMMANDS FOR ACTIVE TECHNOLOGIES][ONLY COMMANDS FOR ACTIVE TECHNOLOGIES] ruff check .

## Code Style

Python 3.10+ (Colab default): Follow standard conventions

## Recent Changes
- 004-fix-model-config: Added Python 3.10+ (Google Colab default) + transformers, bitsandbytes, torch, accelerate, pandas, langgraph
- 003-langgraph-agent-upload: Added Python 3.10+ (Colab default) + langgraph, langchain-core, transformers, bitsandbytes, torch, accelerate, pandas, openpyxl
- 002-hierarchical-output-format: Added Python 3.10+ (Colab default) - inherited from 001-icu-handoff-agents + transformers, bitsandbytes, torch, accelerate, pandas (existing) + no new dependencies


<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
