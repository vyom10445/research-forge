from agents import build_search_agent , build_reader_agent , writer_chain , critic_chain


def run_research_pipeline(topic : str)-> dict:

    state = {}


    #search agent working
    print("step 1 - search agent is working...")

    search_agent = build_search_agent()
    search_result = search_agent.invoke(
        {
            "messages" : [("user" , f"Find recent, reliable and detailed information about: {topic}")]
        }
    )
    state["search_results"] = search_result["messages"][-1].content
    print("\n search results ", state["search_results"])


    # step 2 - reader agent
    print("step 2 - reader agent is scraping top resources")

    reader_agent = build_reader_agent()
    reader_agent.invoke(
        {
            "messages" : [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results'][:800]}")]
        }
    )