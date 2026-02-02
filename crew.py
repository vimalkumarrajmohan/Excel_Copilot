import streamlit as st
from crewai import Crew, Process
from tasks import ExcelAnalystTasks
from agents import ExcelAnalystAgents


class ExcelAnalystCrew():

    def __init__(self, query, code_template):
        self.query = query
        self.code_template = code_template
        self.output_placeholder = st.empty()

    def run(self, query):
        agents = ExcelAnalystAgents()
        code_analyst_agent = agents.code_analyst_agent(code_template = self.code_template)
        code_modifier_agent = agents.code_modifier_agent(code_template = self.code_template, 
                                                         query = self.query)
        final_code_agent = agents.final_code_agent(code_template = self.code_template)


        tasks = ExcelAnalystTasks()
        code_analyst_task = tasks.code_analyst_task(agent = code_analyst_agent,
                                                    code_template = self.code_template,
                                                    query = self.query)
        code_modifier_task = tasks.code_modifier_task(agent = code_modifier_agent,
                                                      code_template = self.code_template,
                                                      context = [code_analyst_task],
                                                      query = self.query)
        final_code_task = tasks.final_code_task(agent = final_code_agent,
                                                code_template = self.code_template,
                                                context = [code_analyst_task, code_modifier_task],
                                                query = self.query)
        
        
        crew = Crew(agents=[code_analyst_agent,
                            code_modifier_agent,
                            final_code_agent
                            ],
                    tasks = [code_analyst_task, 
                             code_modifier_task,
                             final_code_task
                             ],
                    process = Process.sequential,
                    verbose = True,)
        
        result = crew.kickoff()

        return result