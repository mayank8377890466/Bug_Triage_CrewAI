import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew
from crewai import LLM

load_dotenv()

#Brain
command_llm = LLM(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

#Step-1 : Define the Agent
agent_1 = Agent(
    role="QA Engineer",
    goal="Analyse the feature and the requirement and create the testcases.",
    backstory="You are a QA Engineer of 15 years of experience of creating testplan and testcases",
    llm=command_llm,
    verbose=True
)

#Step-2 : Give the task to the agent
test_case_task = Task(
    description="create 5-10 test scenarios",
    expected_output="A number list of 5-10 test scenarios with brief test description for app.vwo.com for login page",
    agent=agent_1
)

#Step-3 : Add them ro the Crew
crew = Crew(
    agents=[agent_1],
    tasks=[test_case_task],
    verbose=True
)

result = crew.kickoff()
print(result)

