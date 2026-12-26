import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.agents import AgentsClient
from azure.ai.agents.models import AzureAISearchTool

load_dotenv()

ep = os.environ["PROJECT_ENDPOINT"]
mdl = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4o")
s_conn = os.environ["AZURE_AI_SEARCH_CONNECTION_NAME"]
s_idx = os.environ["AZURE_AI_SEARCH_INDEX_NAME"]

cred = DefaultAzureCredential()

with AIProjectClient(endpoint=ep, credential=cred) as proj:
    cid = proj.connections.get(s_conn).id

search = AzureAISearchTool(index_connection_id=cid, index_name=s_idx)

with AgentsClient(endpoint=ep, credential=cred) as ag:
    bot = ag.create_agent(
        model=mdl,
        name="rag-bot",
        instructions="Use the search index and cite sources.",
        tools=search.definitions,
        tool_resources=search.resources,
    )

    th = ag.threads.create()
    ag.messages.create(thread_id=th.id, role="user", content="Summarize the key policies.")
    ag.runs.create_and_process(thread_id=th.id, agent_id=bot.id)

    ag.delete_agent(bot.id)
