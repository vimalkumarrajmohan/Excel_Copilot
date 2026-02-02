from crewai import Task


class ExcelAnalystTasks():

    def code_analyst_task (self, agent, code_template, query):
        return Task(description = f"""Understand the code template {code_template} so that the modifications can be done on top of the template based on users query {query}.""",
                    expected_output = f"""Clear understanding of the code template {code_template} which can help agents modify based on users query {query}""",
                    agent = agent,)
    

    def code_modifier_task(self, agent, code_template, context, query):
        return Task(description = f"""Understand the users query {query} and generate only the logic or formula for the users query {query} and
                                    modify the code template {code_template} only on the  ***CUSTOM LOGIC*** part  and the columns_to_edit of the code template {code_template}.""",
                    expected_output = f"""Given code template {code_template} with modified  ***CUSTOM LOGIC***  and the columns_to_edit according to the users query {query}""",
                    agent = agent,
                    context = context)

    def final_code_task(self, agent, code_template, context, query):
        return Task(description = f"""Your task is to take the modify Python code and and cross verify it with the ethe given code template {code_template}.
                                    The final code must be same as the given code template {code_template} but the ***CUSTOM LOGIC*** and the columns_to_edit part should be modified with the logic based on the users query {query}.""",
                    expected_output = f"""The final code should meet the following requirements:
                                        The final code should be in the given code template {code_template} structure.
                                        Only the ***CUSTOM LOGIC*** part and the columns_to_edit of the code template {code_template} should be updated with the logic or the formula based on the users query {query}.""",
                    agent = agent,
                    context = context)
  
    def __tip_section(self):
        return "If you do your BEST WORK, I'll tip you $100 and grant you any wish you want!"

