# ResearchForge

A multi-agent research pipeline that turns a single topic into a structured, sourced, and critiqued report. Four specialized LangChain agents run in sequence - one searches the web, one reads the best source in depth, one writes the report, and one reviews it - available both as a command-line tool and a Streamlit interface.

**Live app:** [research-forge-ai.streamlit.app](https://research-forge-ai.streamlit.app/)

## Overview

Give ResearchForge a topic and it will:

1. Search the web for recent, reliable sources
2. Scrape the most relevant source for deeper content
3. Draft a structured research report from what it found
4. Critique its own report and score it out of 10

The result is a report with an introduction, key findings, a conclusion, and a source list - plus honest, structured feedback on the report's own strengths and weaknesses.

## Architecture

```
 Topic
   |
   v
[1] Search Agent   --tool: web_search (Tavily)-->  recent sources
   |
   v
[2] Reader Agent   --tool: scrape_url (requests + BeautifulSoup)-->  deep content
   |
   v
[3] Writer Chain   --LCEL prompt | LLM | StrOutputParser-->  structured report
   |
   v
[4] Critic Chain   --LCEL prompt | LLM | StrOutputParser-->  score + feedback
   |
   v
 Final report + critique
```

The Search and Reader stages are tool-calling LangChain agents (`create_agent`) that decide when to call their tool. The Writer and Critic stages are plain LCEL chains (prompt -> LLM -> output parser) - no tool use, just structured generation over the material the earlier stages collected.

## Features

- **End-to-end automation** - one topic in, one reviewed report out
- **Real web research** - live search via the Tavily API, not just model knowledge
- **Source scraping** - pulls full page text from the most relevant result, not just search snippets
- **Self-critique loop** - a dedicated critic agent scores the report and lists concrete strengths and gaps
- **Two interfaces** - a terminal script for quick runs, and a Streamlit UI with a live pipeline tracker
- **Downloadable output** - export the finished report as a Markdown file from the UI

## Tech stack

| Layer | Technology |
|---|---|
| Orchestration | LangChain (`create_agent`, LCEL chains) |
| LLM | OpenAI, via `langchain-openai` |
| Web search | Tavily Search API |
| Web scraping | `requests` + BeautifulSoup |
| UI | Streamlit |
| Config | `python-dotenv` |
| Language | Python |

## Project structure

```
research-forge/
├── agents.py          # Search/Reader agents + Writer/Critic LCEL chains
├── tools.py            # web_search and scrape_url tool implementations
├── pipeline.py          # CLI entry point - runs the full pipeline in the terminal
├── app.py              # Streamlit UI for the same pipeline
├── requirements.txt      # Python dependencies
├── .env                # API keys (not committed)
└── README.md
```

## Getting started

Want to try it without setting anything up? Use the hosted version: [research-forge-ai.streamlit.app](https://research-forge-ai.streamlit.app/)

To run it locally instead:

### 1. Clone the repo

```bash
git clone https://github.com/vyom10445/research-forge.git
cd research-forge
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate      # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
```

- Get an OpenAI API key at [platform.openai.com](https://platform.openai.com)
- Get a Tavily API key at [tavily.com](https://tavily.com)

### 4. Run it

**Streamlit UI:**

```bash
streamlit run app.py
```

**Command line:**

```bash
python pipeline.py
```

You'll be prompted for a research topic, and the pipeline will print its progress through all four stages in the terminal.

## How the pipeline works internally

`run_research_pipeline(topic)` in `pipeline.py` builds and calls each stage in order, threading the output of one stage into the next:

- `build_search_agent()` runs with the `web_search` tool and returns titles, URLs, and snippets for the topic
- `build_reader_agent()` takes those results, picks the most relevant URL, and calls `scrape_url` to pull the full page text
- `writer_chain` combines the search results and scraped content into one research report, structured as Introduction, Key Findings, Conclusion, and Sources
- `critic_chain` reviews that report and returns a score out of 10, strengths, areas to improve, and a one-line verdict

`app.py` wraps the same four calls with a live-updating Streamlit interface, so each stage's status (waiting, active, done) is visible while the pipeline runs, and the final report, critic feedback, and raw research trail are all rendered once it finishes.

## Roadmap

- [ ] Multi-source synthesis (scrape and combine more than one URL per topic)
- [ ] Support for additional LLM providers
- [ ] Persist past reports to disk or a database
- [ ] PDF export alongside Markdown
- [ ] Automated citation formatting

