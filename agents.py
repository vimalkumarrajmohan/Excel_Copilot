import os 
import re
import streamlit as st
from crewai import Agent, LLM




class ExcelAnalystAgents():
    def __init__(self):
        self.llm1 = LLM(temperature = 0,
                        model = "groq/llama3-8b-8192",
                        api_key = os.environ['GROQ_API_KEY'])

        self.llm2 = LLM(temperature = 0,
                        model = "groq/deepseek-r1-distill-llama-70b",
                        api_key = os.environ['GROQ_API_KEY'])

        self.llm3 = LLM(temperature = 0,
                        model = "groq/llama3-8b-8192",
                        # model = "groq/llama-3.3-70b-versatile",
                        api_key = os.environ['GROQ_API_KEY'])

        # self.llm1 = LLM(temperature = 0,
        #                 model = "groq/llama3-70b-8192",
        #                 api_key = os.environ['GROQ_API_KEY'])
        # self.llm2 = LLM(temperature = 0,
        #                 model = "groq/llama-3.1-8b-instant",
        #                 api_key = os.environ['GROQ_API_KEY'])
        # self.llm3 = LLM(temperature = 0,
        #                 model = "groq/mixtral-8x7b-32768",
        #                 api_key = os.environ['GROQ_API_KEY'])
        # self.llm4 = LLM(temperature = 0,
        #                 model = "groq/gemma2-9b-it",
        #                 api_key = os.environ['GROQ_API_KEY'])
        # self.llm5 = LLM(temperature = 0,
        #                 model = "groq/llama3-8b-8192",
        #                 api_key = os.environ['GROQ_API_KEY'])


    def code_analyst_agent(self, code_template):
        return Agent(role = "Code Analyst",
                    goal = f"""Understand the given code template {code_template} which should help other agents to modify this code template""",
                    backstory = f"""A senior-level programmer skilled in understanding the given code template {code_template}.""",
                    llm = self.llm1,
                    verbose = True,)
    
    def code_modifier_agent(self, code_template, query):
        return Agent(role = "Code Modifier",
                    goal = f"""Modify the given code template {code_template} by replacing the ***CUSTOM LOGIC*** part with the logic and the columns_to_edit related to users query {query}""",
                    backstory = f"""As an code modifier expert your task is to understand the users query {query} as well as the given code template {code_template} and
                                    modify the ***CUSTOM LOGIC*** part of the code template {code_template} with the logic  and the columns_to_edit related to users query {query}""",
                    llm = self.llm2,
                    verbose = True,)
    
    def final_code_agent(self, code_template):
        return Agent(role = "Python Developer",
                    goal = """Transform modified Python code into a reusable, interpreter-ready function.""",
                    backstory = f"""You are an expert Python developer specializing in production-ready code.
                                Your task is to make sure the modified code is in the given code template {code_template} format itself.""",
                    llm = self.llm3,
                    verbose = True,)



class StreamToExpander:
    def __init__(self, expander):
        self.expander = expander
        self.buffer = []
        self.colors = ['red', 'green', 'blue', 'orange']  
        self.color_index = 0  

    def write(self, data):
        cleaned_data = re.sub(r'\x1B\[[0-9;]*[mK]', '', data)

        task_match_object = re.search(r'\"task\"\s*:\s*\"(.*?)\"', cleaned_data, re.IGNORECASE)
        task_match_input = re.search(r'task\s*:\s*([^\n]*)', cleaned_data, re.IGNORECASE)
        task_value = None
        if task_match_object:
            task_value = task_match_object.group(1)
        elif task_match_input:
            task_value = task_match_input.group(1).strip()

        if task_value:
            st.toast(":robot_face: " + task_value)
        
        if "Entering new CrewAgentExecutor chain" in cleaned_data:
            self.color_index = (self.color_index + 1) % len(self.colors)  

            cleaned_data = cleaned_data.replace("Entering new CrewAgentExecutor chain", f":{self.colors[self.color_index]}[Entering new CrewAgentExecutor chain]")
        
        if "Code Analyst" in cleaned_data:
            cleaned_data = cleaned_data.replace("Code Analyst", f":{self.colors[self.color_index]}[Code Analyst]")
        if "Code Modifier" in cleaned_data:
            cleaned_data = cleaned_data.replace("Code Modifier", f":{self.colors[self.color_index]}[Code Modifier]")
        if "Final Code" in cleaned_data:
            cleaned_data = cleaned_data.replace("Final Code", f":{self.colors[self.color_index]}[Final Code]")
        
        self.buffer.append(cleaned_data)
        if "\n" in data:
            self.expander.markdown(''.join(self.buffer), unsafe_allow_html=True)
            self.buffer = []